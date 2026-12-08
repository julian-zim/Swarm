# Design Document

Drain Duel is a single-page card game with a human player and a computer opponent. Open `index.html` directly in a browser. The game uses local HTML, CSS, JavaScript, and model weights.

## Duel and turn flow

- Each player starts with 8,000 LP and a randomly drawn 20-card deck. The pool contains 12 monsters and three trap types. Card weights are 12 for normal monsters, 4 for one-tribute monsters, 2 for two-tribute monsters, and 8 for traps. Duplicates are allowed.
- Both players start with five cards. Draw one at the start of each turn, except on the first turn of the duel. A player loses when they reach zero LP or must draw from an empty deck.
- A turn starts in the main phase. Summoning, tributing, setting, flipping, switching positions, and using Reinforcements happen in this phase. Entering the battle phase is optional and ends access to main-phase actions for the turn.

## Monsters and combat

- Each player has five monster slots and normally one summon per turn. Summon a monster in face-up ATK or DEF, or set it in face-down DEF. Monsters with 2,000–3,000 ATK require one tribute, and those above 3,000 require two. Any own monster can be tributed, including a face-down monster. Tributes free slots before the summon.
- A monster can change position once per turn after its summon turn. Flipping a set monster into face-up ATK or DEF counts as that change. A face-up monster stays face-up. The opponent sees a card back until reveal. Attacking a face-down monster reveals it at declaration, even if a trap then cancels the attack. Future effects that access or alter a hidden monster's stats should reveal it first.
- Only a face-up ATK monster from an earlier turn may attack, once per battle phase. An attack targets an enemy monster or hits LP directly if the enemy field is empty. Attacks compare the attacker's ATK with the target's current DEF and drain that DEF in either position. A target in ATK position is destroyed at zero DEF or below. A target in DEF position survives at exactly zero.
- Against an ATK target, an equal or weaker attacker is destroyed. When the attacker is weaker, its player loses the ATK–DEF difference in either target position. A stronger attacker deals that difference to the defender's LP only against an ATK target. A direct attack deals the full ATK to LP.
- At the end of each turn, monsters in DEF on both fields recover up to 2,000 DEF, capped at base DEF.

## Traps and confirmations

- Each side has three trap slots. Setting traps consumes no summon and can fill any open slots in the main phase. A trap is ready from the next turn. Each player can activate one trap per turn and discards it after use.
- **Block Attack** cancels an incoming attack and consumes that attacker's attack for the turn. **Guardian Shield** protects the attacked monster from battle effects until turn end and prevents LP damage to either player from those battles. **Reinforcements** gives one extra summon during the owner's main phase.
- Each CPU action waits for Confirm or Enter. Incoming CPU attacks pause before resolving. The player chooses a trap or declines if a usable trap exists, or uses Confirm otherwise. The outcome waits for a second Confirm. The Confirm button sits at the right of the CPU bar. The log shows the declaration and outcome, with the current CPU action highlighted.
- Battle Phase and End turn sit at the right of the player's action bar. Card-specific controls sit at the left. When the CPU hands the turn back, board clicks are ignored for 0.8 seconds.

## CPU opponents and training

- The opponent selector takes effect on restart. The Simple CPU uses heuristics and estimates an unrevealed enemy monster at 1,500 DEF. It sets strong defenders face-down, prefers favorable combats, and considers the cost of tributes.
- The Trained CPU uses a PPO model trained through self-play and against the Simple CPU. It chooses greedily among legal decisions and sees its own cards plus the opponent's public state. The exported model encodes the first 12 cards in its own hand and uses 107 action indices, including incremental tribute selection. The duel rules allow larger hands.
- The Python rules and heuristic mirror the JavaScript versions. Check both with seeded state replay and compare exported browser inference with Python. Training uses terminal win/loss rewards and a zero reward for capped games. Evaluate the released model on fixed seeds outside training, with 500 games per seat against each opponent. The agreed target for making Trained CPU the default was a 65% win rate against Simple CPU.
- Use the "Swarm" virtual environment in `.venv/Swarm` for Python packages. Training and checkpoint export require PyTorch. Browser play loads the bundled model directly from disk.

## History

The original interviews, superseded specs, implementation notes, and training results are preserved in the [October 29 development log](logs/2026-10-29.md). See the [December 8 project review](logs/2026-12-08.md) for the later audit and fixes.
