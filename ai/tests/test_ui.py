"""Headless Firefox checks for player controls and CPU confirmations.

Run `python -m ai.tests.test_ui` from the Swarm environment.
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

from . import parity as P


PAGE = (P.ROOT / 'index.html').as_uri()


def find(d, selector):
    return d.find_element(By.CSS_SELECTOR, selector)


def click(d, action):
    find(d, f'[data-act="{action}"]').click()


def start(d, mode='simple'):
    d.get(PAGE)
    d.execute_script("document.getElementById('opponent').value = arguments[0];", mode)
    click(d, 'restart')


def test_player_controls(d):
    start(d)
    d.execute_script("""
        const g = window.__game();
        g.summonsLeft = 0;
        g.players[0].hand = [Game.MONSTERS[0]];
        g.players[0].field = [{
          name: 'Sprite', atk: 500, def: 500, baseAtk: 500, baseDef: 500,
          pos: 'atk', summonedTurn: g.turnNo, attacked: false
        }];
    """)
    find(d, '[data-zone="hand"][data-i="0"]').click()
    assert not find(d, '[data-act="summon-atk"]').is_enabled(), 'UI offered a second summon'
    find(d, '[data-zone="myfield"][data-i="0"]').click()
    assert not find(d, '[data-act="switch"]').is_enabled(), 'UI offered a switch on the summon turn'
    click(d, 'battle')
    find(d, '[data-zone="myfield"][data-i="0"]').click()
    assert not d.find_elements(By.CSS_SELECTOR, '[data-act="direct"]'), 'UI offered an attack on the summon turn'


def test_lethal_confirmation(d, with_trap):
    start(d)
    d.execute_script("""
        const g = window.__game();
        const [player, cpu] = g.players;
        player.lp = 500;
        player.traps = arguments[0] ? [{ ...Game.TRAPS[0], setTurn: 0 }] : [];
        cpu.hand = [];
        cpu.deck = [Game.MONSTERS[0]];
        cpu.field = [{
          name: 'Dark Knight', atk: 2400, def: 1800, baseAtk: 2400, baseDef: 1800,
          pos: 'atk', summonedTurn: 0, attacked: false, protected: false
        }];
    """, with_trap)
    click(d, 'end')
    for _ in range(10):
        if d.execute_script('return Boolean(window.__game().pending);'):
            break
        click(d, 'confirm')
    else:
        raise AssertionError('CPU attack never reached the confirmation step')
    assert d.execute_script('return window.__game().players[0].lp;') == 500
    if with_trap:
        assert find(d, '[data-act="trap"]').is_displayed()
        click(d, 'decline')
    else:
        click(d, 'confirm')
    assert find(d, '[data-act="confirm"]').is_displayed(), 'lethal attack skipped the outcome confirmation'
    assert not find(d, '#overlay').is_displayed(), 'game-over dialog covered the outcome'
    assert 'Player takes 2400 damage.' in '\n'.join(e.text for e in d.find_elements(By.CSS_SELECTOR, '#log .current'))
    find(d, 'body').send_keys(Keys.ENTER)
    assert 'You lose' in find(d, '#overlay').text


def test_trained_turn(d):
    start(d, 'trained')
    assert d.execute_script('return TrainedAI.loaded();')
    d.execute_script("""
        const g = window.__game();
        const fixed = Game.newGame(Game.mulberry32(9), ['Player', 'CPU'], { confirmAttacksOn: 0 });
        Object.assign(g, fixed);
    """)
    click(d, 'end')
    for _ in range(30):
        if d.execute_script('return window.__game().turn === 0;'):
            break
        click(d, 'confirm')
    else:
        raise AssertionError('Trained CPU did not finish its turn')
    assert d.execute_script('return window.__game().turnNo;') == 3


def test_missing_model(d):
    d.get('about:blank')
    d.execute_script('document.documentElement.innerHTML = arguments[0];',
                     (P.ROOT / 'index.html').read_text(encoding='utf-8'))
    d.execute_script(P.browser_sources() + (P.ROOT / 'ui.js').read_text(encoding='utf-8'))
    assert find(d, '#opponent').get_property('value') == 'simple'
    assert not find(d, '#opponent option[value="trained"]').is_enabled()


def test_narrow_layout(d):
    d.get(PAGE)
    d.execute_script("""
        const frame = document.createElement('iframe');
        frame.style.width = '320px';
        frame.style.height = '850px';
        frame.src = location.href;
        document.body.replaceChildren(frame);
    """)
    WebDriverWait(d, 5).until(lambda browser: browser.find_elements(By.TAG_NAME, 'iframe'))
    d.switch_to.frame(find(d, 'iframe'))
    WebDriverWait(d, 5).until(lambda browser: browser.find_elements(By.CSS_SELECTOR, '[data-act="end"]'))
    click(d, 'end')
    overflow = d.execute_script('return document.documentElement.scrollWidth - innerWidth;')
    assert overflow <= 0, f'320px layout overflows by {overflow}px during CPU confirmation'
    d.switch_to.default_content()


def main():
    with P.firefox_session() as d:
        d.set_window_size(1280, 960)
        test_player_controls(d)
        test_lethal_confirmation(d, with_trap=False)
        test_lethal_confirmation(d, with_trap=True)
        test_trained_turn(d)
        test_missing_model(d)
        test_narrow_layout(d)
    print('UI PASSED (legal controls, both lethal confirmation paths, trained turn, missing model, 320px layout)')


if __name__ == '__main__':
    main()
