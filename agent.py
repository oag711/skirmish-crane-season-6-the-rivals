"""A working Crane starter agent.

Each unit runs a separate instance of this class. This starter walks forward until it sees an
enemy, then takes one legal step toward the nearest visible enemy and names it. Start at the
``TODO(you)`` comments.
Read ``environment.md`` beside this file for the rules, helpers, and first improvement. Prepare
episode state in ``reset``. The constructor takes no arguments.
"""

from sandbox.crane import action, me, tile, visible, zone
from sandbox.observation_types import AxialPosition, SkirmishAction, SkirmishObservation


class Agent:
    """Marches toward the enemy side, then steps toward the nearest visible enemy."""

    def reset(self, seed, observation) -> None:
        # Called once before each match. The opening observation is available here for
        # precomputation outside the decision clock. This starter stores no state.
        pass

    def act(self, observation: SkirmishObservation) -> SkirmishAction:
        # The enemies this unit can see.
        enemies = visible.enemies(observation)
        allies = visible.allies(observation)

        # This unit's current {"q": ..., "r": ...} position.
        here = me.position(observation)

        unit_type = me.unit_type(observation)
        unit_id = me.unit_id(observation)
        hit_points = me.hit_points(observation)

        # Find this unit's assigned capture zone.
        unit_number = int(unit_id.split("_")[-1])
        zone_number = unit_number // 2

        if zone_number > 2:
            zone_number = 2

        # Cavalry 0-1 pressure the left zone.
        # Cavalry 2-3 charge toward the middle zone.
        # Cavalry 4-5 pressure the right zone.
        zones = zone.zones(observation)
        target_zone = zones[zone_number]
        zone_center = target_zone["center"]
        zone_tiles = target_zone["tiles"]

        # The closest enemy in sight. min returns the enemy dictionary, not the distance.
        nearest = None
        nearest_distance = 100

        for enemy in enemies:
            enemy_distance = tile.distance(here, enemy["position"])

            if enemy_distance < nearest_distance:
                nearest = enemy
                nearest_distance = enemy_distance

        # Find the closest enemy cavalry.
        nearest_enemy_cavalry = None
        enemy_cavalry_distance = 100

        for enemy in enemies:
            if "cavalry" in enemy["unit_id"]:
                enemy_distance = tile.distance(here, enemy["position"])

                if enemy_distance < enemy_cavalry_distance:
                    nearest_enemy_cavalry = enemy
                    enemy_cavalry_distance = enemy_distance

        # Find the closest friendly cavalry to help support the archers.
        nearest_friendly_cavalry = None
        friendly_cavalry_distance = 100

        for ally in allies:
            if "cavalry" in ally["unit_id"]:
                ally_distance = tile.distance(here, ally["position"])

                if ally_distance < friendly_cavalry_distance:
                    nearest_friendly_cavalry = ally
                    friendly_cavalry_distance = ally_distance

        # TODO(you): walking toward the nearest enemy is the entire strategy, and it is weak.
        # An archer should shoot and back away, cavalry should swing wide for a flank, and a
        # footman should hold the line beside an ally. What should each of your units do?

        # legal_paths includes complete paths, instead of only checking one step.
        legal_paths = action.legal_paths(observation)

        best_path = 0
        best_score = -10000

        for path_id in legal_paths:
            end_position = tile.at_path_end(here, path_id)

            distance_to_zone = tile.distance(end_position, zone_center)

            distance_to_enemy = 100
            if nearest is not None:
                distance_to_enemy = tile.distance(
                    end_position, nearest["position"]
                )

            path_score = 0

            # Footmen focus on capturing and defending their assigned zone.
            if unit_type == "footman":
                path_score = -distance_to_zone * 3

                if end_position in zone_tiles:
                    path_score = path_score + 12

                if distance_to_enemy <= 1:
                    path_score = path_score + 3

            # Archers stay near their cavalry and support them from a distance.
            elif unit_type == "archer":
                path_score = -abs(distance_to_zone - 2) * 2

                # Follow friendly cavalry and try to stay 2-3 tiles away.
                if nearest_friendly_cavalry is not None:
                    distance_to_friendly_cavalry = tile.distance(
                        end_position, nearest_friendly_cavalry["position"]
                    )

                    path_score = path_score - abs(
                        distance_to_friendly_cavalry - 2
                    ) * 4

                    if distance_to_friendly_cavalry > 3:
                        path_score = path_score - 2

                # Attack enemies that are within archer range.
                if distance_to_enemy <= 6:
                    path_score = path_score + 3

                # Avoid ending right next to an enemy.
                if distance_to_enemy <= 1:
                    path_score = path_score - 8

                # Move away from enemy cavalry when they get dangerously close.
                if nearest_enemy_cavalry is not None:
                    enemy_cavalry_after_move = tile.distance(
                        end_position, nearest_enemy_cavalry["position"]
                    )

                    if enemy_cavalry_after_move <= 3:
                        path_score = path_score + enemy_cavalry_after_move * 4

                    if enemy_cavalry_after_move <= 1:
                        path_score = path_score - 10

            # Cavalry move toward enemies and pressure capture zones.
            elif unit_type == "cavalry":
                path_score = -distance_to_zone * 2

                # Middle cavalry are more aggressive and focus on charging forward.
                if unit_number == 2 or unit_number == 3:
                    path_score = path_score - distance_to_enemy * 1.5

                    if distance_to_enemy <= 1:
                        path_score = path_score + 8

                # Left and right cavalry pressure their assigned zones.
                else:
                    if distance_to_enemy <= 1:
                        path_score = path_score + 6

                    if distance_to_enemy <= 3:
                        path_score = path_score + 2

                # Count nearby enemies to see if the cavalry is in serious danger.
                nearby_enemies = 0

                for enemy in enemies:
                    enemy_distance = tile.distance(
                        end_position, enemy["position"]
                    )

                    if enemy_distance <= 2:
                        nearby_enemies = nearby_enemies + 1

                # Cavalry should retreat only when they are in serious danger.
                if hit_points <= 3 and nearby_enemies >= 1:
                    path_score = path_score - 12

                if hit_points <= 5 and nearby_enemies >= 3:
                    path_score = path_score - 12

                # Reward movement that can activate the cavalry charge.
                movement_distance = tile.distance(here, end_position)

                if movement_distance >= 3:
                    path_score = path_score + 4

            # Prefer staying when already holding a capture zone.
            if end_position in zone_tiles:
                path_score = path_score + 3

            # Select the highest-scoring legal path.
            if path_score > best_score:
                best_score = path_score
                best_path = path_id

        # Naming a target makes the strike prefer that enemy. Any visible enemy can be named,
        # so both orders below are legal.
        attack_target = None
        attack_distance = 100

        if unit_type == "archer":
            attack_range = 6
        else:
            attack_range = 1

        final_position = tile.at_path_end(here, best_path)

        for enemy in enemies:
            enemy_distance = tile.distance(
                final_position, enemy["position"]
            )

            if enemy_distance <= attack_range:
                if enemy_distance < attack_distance:
                    attack_distance = enemy_distance
                    attack_target = enemy["unit_id"]

        # Stay and attack, or move and attack.
        if best_path == 0:
            if attack_target is not None:
                return action.stay(attack_target, observation)

            return action.stay(observation=observation)

        if attack_target is not None:
            return action.move(best_path, attack_target, observation)

        return action.move(best_path, observation=observation)

    def _step_toward(self, observation: SkirmishObservation, goal: AxialPosition) -> int:
        """Return the single step that most closes the gap to goal, or 0 when none does."""
        # TODO(you): only single steps are tried here. A path can contain four steps, and cavalry
        # has four movement points, so most of that speed goes to waste.
        here = me.position(observation)

        # Standing still is path id 0. A step must reduce the distance to be worth taking.
        best_step = 0
        best_distance = tile.distance(here, goal)

        for step in action.legal_steps(observation):
            # at_path_end gives the landing tile, so this is the distance after the step.
            step_distance = tile.distance(tile.at_path_end(here, step), goal)

            # Remember this step if it is the best one so far.
            if step_distance < best_distance:
                best_step, best_distance = step, step_distance

        return best_step

    # Optional: a reinforcement-learning hook called after every step with that step's
    # transition. Its time counts against the timing and episode budget. The order argument is
    # what act returned. It is named order so it does not shadow the action helpers.
    #
    # def learn(self, observation, order: SkirmishAction, reward: float, terminated: bool) -> None:
    #     ...

    # Optional: messaging. Season settings enable it from Season 3 onward. When enabled, chat runs
    # after a unit chooses its order and receives messages that arrived since its previous
    # activation. Return each message with a recipient and text. Use None to broadcast to both
    # sides, or a player id such as "player_2", not a unit id, to send directly to one ally. The
    # rosters in the observation map each player to its unit. By default, text is limited to 200
    # characters.
    # A direct message reaches its allied unit at its next activation, after that unit chooses its
    # own order. Every message is recorded and shown in replays, so nothing you send is ever secret.
    # Return nothing to stay silent.
    #
    # def chat(self, inbox: list[dict]) -> list[dict] | None:
    #     ...