# Design Document

## Product scope

Drain Duel is a single-page card game for one human against a computer opponent. Opening `index.html` directly in a browser starts an offline duel with no build step or external service. The board shows both fields, each player's LP, deck and hand counts, the human's hand, the current phase, and the duel log. The player can restart the duel.

## Decks, turns, and winning

- Each player starts with 8,000 LP and a randomly drawn 20-card deck. The pool contains 12 monsters and three trap types. Card weights are 12 for normal monsters, 4 for one-tribute monsters, 2 for two-tribute monsters, and 8 for traps. Duplicates are allowed.
- Both players start with five cards. Draw one at the start of each turn, skipping the draw on the first turn of the duel. A player loses when they reach zero LP or must draw from an empty deck.
- Each turn begins in the main phase. Summoning, tributing, setting, flipping, switching positions, and using Reinforcements happen in this phase. The player may end the turn from the main phase or enter the battle phase. The battle phase allows attacks and defensive trap responses until the turn ends.

## Monsters and combat

- Each player has five monster slots and normally one summon per turn. Monsters can be summoned in face-up ATK or DEF, or set in face-down DEF. Monsters with 2,000–3,000 ATK require one tribute, and those above 3,000 require two. Any own monster can be tributed, including a face-down monster. Tributes free slots before the summon.
- A monster can change position once per turn after its summon turn. Flipping a set monster into face-up ATK or DEF counts as that change. A face-up monster stays face-up. The opponent sees a card back until reveal, and the duel log keeps its identity hidden until then. Attacking a face-down monster reveals it at declaration, even if a trap cancels the attack. Card effects that use or change a hidden monster's stats reveal it first.
- Only a face-up ATK monster from an earlier turn may attack, once per battle phase. It attacks an enemy monster or deals its full ATK directly to LP when the enemy field is empty.
- Attacks compare the attacker's ATK with the target's current DEF and drain that DEF in either position. An ATK-position target is destroyed at zero DEF or below. A DEF-position target is destroyed only below zero.
- Against an ATK-position target, an equal or weaker attacker is destroyed. If the attacker is weaker, its player loses the amount by which the target's DEF exceeds its ATK, in either target position. If the attacker is stronger, the defending player loses the excess ATK only against an ATK-position target.
- At turn end, DEF-position monsters on both fields recover up to 2,000 DEF, capped at base DEF.

## Traps and the player interface

- Each side has three trap slots. Setting traps uses no summon and can fill any open slots during the main phase. A trap is ready from the next turn. Each player can activate one trap per turn and discards it after use.
- **Block Attack** cancels an incoming attack and uses up that monster's attack. **Guardian Shield** protects the attacked monster until turn end, preventing DEF drain, monster destruction, and LP damage to either player in battles against it. **Reinforcements** gives one extra summon during the owner's main phase.
- On the CPU's turn, each action waits for Confirm or Enter before play continues. Incoming CPU attacks pause before resolution. If the player has a usable trap, they choose it or decline. Otherwise, they confirm the attack. The outcome waits for a separate confirmation, including a lethal attack. When the human attacks, the CPU chooses its response automatically. Confirm sits at the right of the CPU bar. The duel log highlights the current CPU action.
- Battle Phase and End turn sit at the right of the player's action bar. Card-specific controls sit at the left and follow the engine's legal moves. Clicks are ignored for 0.8 seconds after the CPU hands the turn back.

## Opponents and model requirements

- The opponent selector offers Simple CPU and Trained CPU. A selection takes effect when a new duel starts. Use a qualifying Trained CPU model as the default. Fall back to Simple CPU when the trained model is unavailable.
- The Simple CPU uses heuristics, estimates a face-down enemy monster at 1,500 DEF, and considers the cost of tributes. The Trained CPU uses a PPO model trained in both seats against earlier checkpoints and the Simple CPU. Win, loss, and capped games receive rewards of +1, −1, and 0 respectively.
- The trained policy chooses the highest-scoring legal decision, including tribute choices and trap responses. Its hand window covers its first 12 cards. The duel rules allow larger hands. It uses only public opponent information, with face-down values, hand contents, trap identities, and deck order hidden.
- Keep the JavaScript and Python rules, heuristic, model inputs, and legal-action mask in sync. Validate rules and heuristic parity with seeded state replay and require the browser and Python exports to select the same action with logits matching within 0.0001.
- Evaluate a release candidate with 1,000 held-out games per opponent, split evenly between seats. Report the win rate and a 95% confidence interval. A model qualifies as the default at a win rate of at least 65% against the Simple CPU. The evaluation also targets a win rate above 90% against a random legal player.
