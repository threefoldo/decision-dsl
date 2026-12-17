# DecisionDSL v2 · Minimal Case Verification Sheet (20 Real Cases)

Every graph below is computed by Lean 4 (`Run.lean`) from the **Lean-verified rule library** (`universalRules_wellFormed`: 18 rules) and **Lean-verified world KB** (`kbWellFormed`: 22 facts). Nodes are facts (`[Story]`, `[KB]`, `[Derived]`, `[Hyp]`); edges are Lean-verified rules.

## HappyDB-78836 · HappyDB (Family Holiday)

**Problem:** Visiting family for Easter meant driving six hours there and six hours back. The length of the trip had led the writer to plan to stay away. **Decision:** Changed their mind, drove home, and spent Easter with family (reason unstated). **After:** Reported no regrets.

### Interpretation 1 · Holiday Tradition + Salience Reversal (2 hypotheses)
*Status:* `connected=['initial_plan', 'changed_mind', 'actual_action', 'later_feeling'] | open=[]` · *Rules fired:* `10`

```mermaid
flowchart LR
  n1["[Story] occasion(Easter)"]
  n2["[KB] instance_of(Easter, major_family_holiday)"]
  n3["[KB] norm_of(major_family_holiday, gather_with_family_in_person)"]
  n4["[Derived] active_norm(Easter, gather_with_family_in_person)"]
  n5["[Story] option(drive_home)"]
  n6["[Story] has_property(drive_home, long_travel)"]
  n7["[KB] imposes_cost(long_travel, travel_burden)"]
  n8["[Derived] has_cost(drive_home, travel_burden)"]
  n9["[Story] actor(writer)"]
  n10["[Story] fulfills(drive_home, gather_with_family_in_person)"]
  n11["[Derived] expected_behavior(writer, drive_home, gather_with_family_in_person)"]
  n12["[Derived] pro_reason(writer, drive_home, gather_with_family_in_person)"]
  n13["[Story] avoids(stay_away, drive_home)"]
  n14["[Derived] con_reason(writer, drive_home, travel_burden)"]
  n15["[Derived] pro_reason(writer, stay_away, travel_burden)"]
  n16["[Derived] tension(writer, drive_home, gather_with_family_in_person, travel_burden)"]
  n17["[Story] initial_plan(writer, stay_away)"]
  n18["[Derived] explains(initial_plan, stay_away, travel_burden)"]
  n19["[Story] actual_action(writer, drive_home)"]
  n20["[Hyp] outweighs(writer, gather_with_family_in_person, travel_burden)"]
  n21["[Derived] explains(actual_action, drive_home, gather_with_family_in_person)"]
  n22["[Story] changed_mind(writer, stay_away, drive_home)"]
  n23["[Hyp] salience_shift(writer, gather_with_family_in_person)"]
  n24["[Derived] explains(changed_mind, drive_home, gather_with_family_in_person)"]
  n25["[Story] later_feeling(writer, no_regrets)"]
  n26["[KB] instance_of(no_regrets, positive_feeling)"]
  n27["[Derived] coherent(later_feeling, no_regrets, gather_with_family_in_person)"]
  n1 -->|"u_category_norm"| n4
  n2 -->|"u_category_norm"| n4
  n3 -->|"u_category_norm"| n4
  n5 -->|"u_property_cost"| n8
  n6 -->|"u_property_cost"| n8
  n7 -->|"u_property_cost"| n8
  n9 -->|"u_norm_expects"| n11
  n4 -->|"u_norm_expects"| n11
  n10 -->|"u_norm_expects"| n11
  n11 -->|"u_expectation_motivates"| n12
  n9 -->|"u_cost_deters"| n14
  n8 -->|"u_cost_deters"| n14
  n13 -->|"u_cost_deters"| n14
  n9 -->|"u_cost_deters"| n15
  n8 -->|"u_cost_deters"| n15
  n13 -->|"u_cost_deters"| n15
  n12 -->|"u_competing_forces"| n16
  n14 -->|"u_competing_forces"| n16
  n17 -->|"u_connect_initial_plan"| n18
  n15 -->|"u_connect_initial_plan"| n18
  n16 -->|"u_connect_action_precedence"| n21
  n19 -->|"u_connect_action_precedence"| n21
  n20 -->|"u_connect_action_precedence"| n21
  n17 -->|"u_connect_reversal"| n24
  n22 -->|"u_connect_reversal"| n24
  n12 -->|"u_connect_reversal"| n24
  n23 -->|"u_connect_reversal"| n24
  n19 -->|"u_connect_outcome"| n27
  n12 -->|"u_connect_outcome"| n27
  n25 -->|"u_connect_outcome"| n27
  n26 -->|"u_connect_outcome"| n27
```

**Edges (Lean-verified rules):**
- `occasion(Easter)` ∧ `instance_of(Easter, major_family_holiday)` ∧ `norm_of(major_family_holiday, gather_with_family_in_person)` —**`u_category_norm`**→ `active_norm(Easter, gather_with_family_in_person)`
- `option(drive_home)` ∧ `has_property(drive_home, long_travel)` ∧ `imposes_cost(long_travel, travel_burden)` —**`u_property_cost`**→ `has_cost(drive_home, travel_burden)`
- `actor(writer)` ∧ `active_norm(Easter, gather_with_family_in_person)` ∧ `fulfills(drive_home, gather_with_family_in_person)` —**`u_norm_expects`**→ `expected_behavior(writer, drive_home, gather_with_family_in_person)`
- `expected_behavior(writer, drive_home, gather_with_family_in_person)` —**`u_expectation_motivates`**→ `pro_reason(writer, drive_home, gather_with_family_in_person)`
- `actor(writer)` ∧ `has_cost(drive_home, travel_burden)` ∧ `avoids(stay_away, drive_home)` —**`u_cost_deters`**→ `con_reason(writer, drive_home, travel_burden)`
- `actor(writer)` ∧ `has_cost(drive_home, travel_burden)` ∧ `avoids(stay_away, drive_home)` —**`u_cost_deters`**→ `pro_reason(writer, stay_away, travel_burden)`
- `pro_reason(writer, drive_home, gather_with_family_in_person)` ∧ `con_reason(writer, drive_home, travel_burden)` —**`u_competing_forces`**→ `tension(writer, drive_home, gather_with_family_in_person, travel_burden)`
- `initial_plan(writer, stay_away)` ∧ `pro_reason(writer, stay_away, travel_burden)` —**`u_connect_initial_plan`**→ `explains(initial_plan, stay_away, travel_burden)`
- `tension(writer, drive_home, gather_with_family_in_person, travel_burden)` ∧ `actual_action(writer, drive_home)` ∧ `outweighs(writer, gather_with_family_in_person, travel_burden)` —**`u_connect_action_precedence`**→ `explains(actual_action, drive_home, gather_with_family_in_person)`
- `initial_plan(writer, stay_away)` ∧ `changed_mind(writer, stay_away, drive_home)` ∧ `pro_reason(writer, drive_home, gather_with_family_in_person)` ∧ `salience_shift(writer, gather_with_family_in_person)` —**`u_connect_reversal`**→ `explains(changed_mind, drive_home, gather_with_family_in_person)`
- `actual_action(writer, drive_home)` ∧ `pro_reason(writer, drive_home, gather_with_family_in_person)` ∧ `later_feeling(writer, no_regrets)` ∧ `instance_of(no_regrets, positive_feeling)` —**`u_connect_outcome`**→ `coherent(later_feeling, no_regrets, gather_with_family_in_person)`

### Interpretation 2 · Family Connection Rival (2 hypotheses)
*Status:* `connected=['initial_plan', 'changed_mind', 'actual_action', 'later_feeling'] | open=[]` · *Rules fired:* `9`

```mermaid
flowchart LR
  n1["[Story] option(drive_home)"]
  n2["[Story] instance_of(drive_home, direct_contact_channel)"]
  n3["[KB] promotes(direct_contact_channel, social_connection)"]
  n4["[Derived] promotes(drive_home, social_connection)"]
  n5["[Story] has_property(drive_home, long_travel)"]
  n6["[KB] imposes_cost(long_travel, travel_burden)"]
  n7["[Derived] has_cost(drive_home, travel_burden)"]
  n8["[Story] has_goal(writer, social_connection)"]
  n9["[Derived] pro_reason(writer, drive_home, social_connection)"]
  n10["[Story] actor(writer)"]
  n11["[Story] avoids(stay_away, drive_home)"]
  n12["[Derived] con_reason(writer, drive_home, travel_burden)"]
  n13["[Derived] pro_reason(writer, stay_away, travel_burden)"]
  n14["[Derived] tension(writer, drive_home, social_connection, travel_burden)"]
  n15["[Story] initial_plan(writer, stay_away)"]
  n16["[Derived] explains(initial_plan, stay_away, travel_burden)"]
  n17["[Story] actual_action(writer, drive_home)"]
  n18["[Hyp] outweighs(writer, social_connection, travel_burden)"]
  n19["[Derived] explains(actual_action, drive_home, social_connection)"]
  n20["[Story] changed_mind(writer, stay_away, drive_home)"]
  n21["[Hyp] salience_shift(writer, social_connection)"]
  n22["[Derived] explains(changed_mind, drive_home, social_connection)"]
  n23["[Story] later_feeling(writer, no_regrets)"]
  n24["[KB] instance_of(no_regrets, positive_feeling)"]
  n25["[Derived] coherent(later_feeling, no_regrets, social_connection)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_property_cost"| n7
  n5 -->|"u_property_cost"| n7
  n6 -->|"u_property_cost"| n7
  n1 -->|"u_goal_promotes"| n9
  n8 -->|"u_goal_promotes"| n9
  n4 -->|"u_goal_promotes"| n9
  n10 -->|"u_cost_deters"| n12
  n7 -->|"u_cost_deters"| n12
  n11 -->|"u_cost_deters"| n12
  n10 -->|"u_cost_deters"| n13
  n7 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n13
  n9 -->|"u_competing_forces"| n14
  n12 -->|"u_competing_forces"| n14
  n15 -->|"u_connect_initial_plan"| n16
  n13 -->|"u_connect_initial_plan"| n16
  n14 -->|"u_connect_action_precedence"| n19
  n17 -->|"u_connect_action_precedence"| n19
  n18 -->|"u_connect_action_precedence"| n19
  n15 -->|"u_connect_reversal"| n22
  n20 -->|"u_connect_reversal"| n22
  n9 -->|"u_connect_reversal"| n22
  n21 -->|"u_connect_reversal"| n22
  n17 -->|"u_connect_outcome"| n25
  n9 -->|"u_connect_outcome"| n25
  n23 -->|"u_connect_outcome"| n25
  n24 -->|"u_connect_outcome"| n25
```

**Edges (Lean-verified rules):**
- `option(drive_home)` ∧ `instance_of(drive_home, direct_contact_channel)` ∧ `promotes(direct_contact_channel, social_connection)` —**`u_category_promotes`**→ `promotes(drive_home, social_connection)`
- `option(drive_home)` ∧ `has_property(drive_home, long_travel)` ∧ `imposes_cost(long_travel, travel_burden)` —**`u_property_cost`**→ `has_cost(drive_home, travel_burden)`
- `option(drive_home)` ∧ `has_goal(writer, social_connection)` ∧ `promotes(drive_home, social_connection)` —**`u_goal_promotes`**→ `pro_reason(writer, drive_home, social_connection)`
- `actor(writer)` ∧ `has_cost(drive_home, travel_burden)` ∧ `avoids(stay_away, drive_home)` —**`u_cost_deters`**→ `con_reason(writer, drive_home, travel_burden)`
- `actor(writer)` ∧ `has_cost(drive_home, travel_burden)` ∧ `avoids(stay_away, drive_home)` —**`u_cost_deters`**→ `pro_reason(writer, stay_away, travel_burden)`
- `pro_reason(writer, drive_home, social_connection)` ∧ `con_reason(writer, drive_home, travel_burden)` —**`u_competing_forces`**→ `tension(writer, drive_home, social_connection, travel_burden)`
- `initial_plan(writer, stay_away)` ∧ `pro_reason(writer, stay_away, travel_burden)` —**`u_connect_initial_plan`**→ `explains(initial_plan, stay_away, travel_burden)`
- `tension(writer, drive_home, social_connection, travel_burden)` ∧ `actual_action(writer, drive_home)` ∧ `outweighs(writer, social_connection, travel_burden)` —**`u_connect_action_precedence`**→ `explains(actual_action, drive_home, social_connection)`
- `initial_plan(writer, stay_away)` ∧ `changed_mind(writer, stay_away, drive_home)` ∧ `pro_reason(writer, drive_home, social_connection)` ∧ `salience_shift(writer, social_connection)` —**`u_connect_reversal`**→ `explains(changed_mind, drive_home, social_connection)`
- `actual_action(writer, drive_home)` ∧ `pro_reason(writer, drive_home, social_connection)` ∧ `later_feeling(writer, no_regrets)` ∧ `instance_of(no_regrets, positive_feeling)` —**`u_connect_outcome`**→ `coherent(later_feeling, no_regrets, social_connection)`

### Baseline · 0 Hypotheses (shows open gaps before choosing a bridge)
*Status:* `connected=['initial_plan', 'later_feeling'] | open=['changed_mind', 'actual_action']` · *Rules fired:* `8`

```mermaid
flowchart LR
  n1["[Story] occasion(Easter)"]
  n2["[KB] instance_of(Easter, major_family_holiday)"]
  n3["[KB] norm_of(major_family_holiday, gather_with_family_in_person)"]
  n4["[Derived] active_norm(Easter, gather_with_family_in_person)"]
  n5["[Story] option(drive_home)"]
  n6["[Story] has_property(drive_home, long_travel)"]
  n7["[KB] imposes_cost(long_travel, travel_burden)"]
  n8["[Derived] has_cost(drive_home, travel_burden)"]
  n9["[Story] actor(writer)"]
  n10["[Story] fulfills(drive_home, gather_with_family_in_person)"]
  n11["[Derived] expected_behavior(writer, drive_home, gather_with_family_in_person)"]
  n12["[Derived] pro_reason(writer, drive_home, gather_with_family_in_person)"]
  n13["[Story] avoids(stay_away, drive_home)"]
  n14["[Derived] con_reason(writer, drive_home, travel_burden)"]
  n15["[Derived] pro_reason(writer, stay_away, travel_burden)"]
  n16["[Derived] tension(writer, drive_home, gather_with_family_in_person, travel_burden)"]
  n17["[Story] initial_plan(writer, stay_away)"]
  n18["[Derived] explains(initial_plan, stay_away, travel_burden)"]
  n19["[Story] actual_action(writer, drive_home)"]
  n20["[Story] later_feeling(writer, no_regrets)"]
  n21["[KB] instance_of(no_regrets, positive_feeling)"]
  n22["[Derived] coherent(later_feeling, no_regrets, gather_with_family_in_person)"]
  n23["[Story] changed_mind(writer, stay_away, drive_home)"]
  n1 -->|"u_category_norm"| n4
  n2 -->|"u_category_norm"| n4
  n3 -->|"u_category_norm"| n4
  n5 -->|"u_property_cost"| n8
  n6 -->|"u_property_cost"| n8
  n7 -->|"u_property_cost"| n8
  n9 -->|"u_norm_expects"| n11
  n4 -->|"u_norm_expects"| n11
  n10 -->|"u_norm_expects"| n11
  n11 -->|"u_expectation_motivates"| n12
  n9 -->|"u_cost_deters"| n14
  n8 -->|"u_cost_deters"| n14
  n13 -->|"u_cost_deters"| n14
  n9 -->|"u_cost_deters"| n15
  n8 -->|"u_cost_deters"| n15
  n13 -->|"u_cost_deters"| n15
  n12 -->|"u_competing_forces"| n16
  n14 -->|"u_competing_forces"| n16
  n17 -->|"u_connect_initial_plan"| n18
  n15 -->|"u_connect_initial_plan"| n18
  n19 -->|"u_connect_outcome"| n22
  n12 -->|"u_connect_outcome"| n22
  n20 -->|"u_connect_outcome"| n22
  n21 -->|"u_connect_outcome"| n22
```

**Edges (Lean-verified rules):**
- `occasion(Easter)` ∧ `instance_of(Easter, major_family_holiday)` ∧ `norm_of(major_family_holiday, gather_with_family_in_person)` —**`u_category_norm`**→ `active_norm(Easter, gather_with_family_in_person)`
- `option(drive_home)` ∧ `has_property(drive_home, long_travel)` ∧ `imposes_cost(long_travel, travel_burden)` —**`u_property_cost`**→ `has_cost(drive_home, travel_burden)`
- `actor(writer)` ∧ `active_norm(Easter, gather_with_family_in_person)` ∧ `fulfills(drive_home, gather_with_family_in_person)` —**`u_norm_expects`**→ `expected_behavior(writer, drive_home, gather_with_family_in_person)`
- `expected_behavior(writer, drive_home, gather_with_family_in_person)` —**`u_expectation_motivates`**→ `pro_reason(writer, drive_home, gather_with_family_in_person)`
- `actor(writer)` ∧ `has_cost(drive_home, travel_burden)` ∧ `avoids(stay_away, drive_home)` —**`u_cost_deters`**→ `con_reason(writer, drive_home, travel_burden)`
- `actor(writer)` ∧ `has_cost(drive_home, travel_burden)` ∧ `avoids(stay_away, drive_home)` —**`u_cost_deters`**→ `pro_reason(writer, stay_away, travel_burden)`
- `pro_reason(writer, drive_home, gather_with_family_in_person)` ∧ `con_reason(writer, drive_home, travel_burden)` —**`u_competing_forces`**→ `tension(writer, drive_home, gather_with_family_in_person, travel_burden)`
- `initial_plan(writer, stay_away)` ∧ `pro_reason(writer, stay_away, travel_burden)` —**`u_connect_initial_plan`**→ `explains(initial_plan, stay_away, travel_burden)`
- `actual_action(writer, drive_home)` ∧ `pro_reason(writer, drive_home, gather_with_family_in_person)` ∧ `later_feeling(writer, no_regrets)` ∧ `instance_of(no_regrets, positive_feeling)` —**`u_connect_outcome`**→ `coherent(later_feeling, no_regrets, gather_with_family_in_person)`

---

## HappyDB-75932 · HappyDB (Health & Habit)

**Problem:** Eating out with a friend one morning. The writer usually ordered soda and was trying to get healthy again. **Decision:** Asked for water instead of their usual soda. **After:** Felt good about the change.

### Interpretation 1 · Precedence Bridge (1 hypothesis)
*Status:* `connected=['initial_plan', 'actual_action', 'later_feeling'] | open=[]` · *Rules fired:* `10`

```mermaid
flowchart LR
  n1["[Story] option(order_water)"]
  n2["[Story] instance_of(order_water, healthy_habit)"]
  n3["[KB] promotes(healthy_habit, health_wellbeing)"]
  n4["[Derived] promotes(order_water, health_wellbeing)"]
  n5["[Story] option(order_soda)"]
  n6["[Story] instance_of(order_soda, unhealthy_choice)"]
  n7["[KB] harms(unhealthy_choice, health_wellbeing)"]
  n8["[Derived] harms(order_soda, health_wellbeing)"]
  n9["[Story] has_property(order_water, social_emotional_friction)"]
  n10["[KB] imposes_cost(social_emotional_friction, emotional_cost)"]
  n11["[Derived] has_cost(order_water, emotional_cost)"]
  n12["[Story] has_goal(writer, health_wellbeing)"]
  n13["[Derived] pro_reason(writer, order_water, health_wellbeing)"]
  n14["[Derived] con_reason(writer, order_soda, health_wellbeing)"]
  n15["[Story] actor(writer)"]
  n16["[Story] avoids(order_soda, order_water)"]
  n17["[Derived] con_reason(writer, order_water, emotional_cost)"]
  n18["[Derived] pro_reason(writer, order_soda, emotional_cost)"]
  n19["[Derived] tension(writer, order_water, health_wellbeing, emotional_cost)"]
  n20["[Derived] tension(writer, order_soda, emotional_cost, health_wellbeing)"]
  n21["[Story] initial_plan(writer, order_soda)"]
  n22["[Derived] explains(initial_plan, order_soda, emotional_cost)"]
  n23["[Story] actual_action(writer, order_water)"]
  n24["[Hyp] outweighs(writer, health_wellbeing, emotional_cost)"]
  n25["[Derived] explains(actual_action, order_water, health_wellbeing)"]
  n26["[Story] later_feeling(writer, felt_good)"]
  n27["[KB] instance_of(felt_good, positive_feeling)"]
  n28["[Derived] coherent(later_feeling, felt_good, health_wellbeing)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n5 -->|"u_category_harms"| n8
  n6 -->|"u_category_harms"| n8
  n7 -->|"u_category_harms"| n8
  n1 -->|"u_property_cost"| n11
  n9 -->|"u_property_cost"| n11
  n10 -->|"u_property_cost"| n11
  n1 -->|"u_goal_promotes"| n13
  n12 -->|"u_goal_promotes"| n13
  n4 -->|"u_goal_promotes"| n13
  n5 -->|"u_goal_harms"| n14
  n12 -->|"u_goal_harms"| n14
  n8 -->|"u_goal_harms"| n14
  n15 -->|"u_cost_deters"| n17
  n11 -->|"u_cost_deters"| n17
  n16 -->|"u_cost_deters"| n17
  n15 -->|"u_cost_deters"| n18
  n11 -->|"u_cost_deters"| n18
  n16 -->|"u_cost_deters"| n18
  n13 -->|"u_competing_forces"| n19
  n17 -->|"u_competing_forces"| n19
  n18 -->|"u_competing_forces"| n20
  n14 -->|"u_competing_forces"| n20
  n21 -->|"u_connect_initial_plan"| n22
  n18 -->|"u_connect_initial_plan"| n22
  n19 -->|"u_connect_action_precedence"| n25
  n23 -->|"u_connect_action_precedence"| n25
  n24 -->|"u_connect_action_precedence"| n25
  n23 -->|"u_connect_outcome"| n28
  n13 -->|"u_connect_outcome"| n28
  n26 -->|"u_connect_outcome"| n28
  n27 -->|"u_connect_outcome"| n28
```

**Edges (Lean-verified rules):**
- `option(order_water)` ∧ `instance_of(order_water, healthy_habit)` ∧ `promotes(healthy_habit, health_wellbeing)` —**`u_category_promotes`**→ `promotes(order_water, health_wellbeing)`
- `option(order_soda)` ∧ `instance_of(order_soda, unhealthy_choice)` ∧ `harms(unhealthy_choice, health_wellbeing)` —**`u_category_harms`**→ `harms(order_soda, health_wellbeing)`
- `option(order_water)` ∧ `has_property(order_water, social_emotional_friction)` ∧ `imposes_cost(social_emotional_friction, emotional_cost)` —**`u_property_cost`**→ `has_cost(order_water, emotional_cost)`
- `option(order_water)` ∧ `has_goal(writer, health_wellbeing)` ∧ `promotes(order_water, health_wellbeing)` —**`u_goal_promotes`**→ `pro_reason(writer, order_water, health_wellbeing)`
- `option(order_soda)` ∧ `has_goal(writer, health_wellbeing)` ∧ `harms(order_soda, health_wellbeing)` —**`u_goal_harms`**→ `con_reason(writer, order_soda, health_wellbeing)`
- `actor(writer)` ∧ `has_cost(order_water, emotional_cost)` ∧ `avoids(order_soda, order_water)` —**`u_cost_deters`**→ `con_reason(writer, order_water, emotional_cost)`
- `actor(writer)` ∧ `has_cost(order_water, emotional_cost)` ∧ `avoids(order_soda, order_water)` —**`u_cost_deters`**→ `pro_reason(writer, order_soda, emotional_cost)`
- `pro_reason(writer, order_water, health_wellbeing)` ∧ `con_reason(writer, order_water, emotional_cost)` —**`u_competing_forces`**→ `tension(writer, order_water, health_wellbeing, emotional_cost)`
- `pro_reason(writer, order_soda, emotional_cost)` ∧ `con_reason(writer, order_soda, health_wellbeing)` —**`u_competing_forces`**→ `tension(writer, order_soda, emotional_cost, health_wellbeing)`
- `initial_plan(writer, order_soda)` ∧ `pro_reason(writer, order_soda, emotional_cost)` —**`u_connect_initial_plan`**→ `explains(initial_plan, order_soda, emotional_cost)`
- `tension(writer, order_water, health_wellbeing, emotional_cost)` ∧ `actual_action(writer, order_water)` ∧ `outweighs(writer, health_wellbeing, emotional_cost)` —**`u_connect_action_precedence`**→ `explains(actual_action, order_water, health_wellbeing)`
- `actual_action(writer, order_water)` ∧ `pro_reason(writer, order_water, health_wellbeing)` ∧ `later_feeling(writer, felt_good)` ∧ `instance_of(felt_good, positive_feeling)` —**`u_connect_outcome`**→ `coherent(later_feeling, felt_good, health_wellbeing)`

### Baseline · 0 Hypotheses (tension exposed, action open)
*Status:* `connected=['initial_plan', 'later_feeling'] | open=['actual_action']` · *Rules fired:* `9`

```mermaid
flowchart LR
  n1["[Story] option(order_water)"]
  n2["[Story] instance_of(order_water, healthy_habit)"]
  n3["[KB] promotes(healthy_habit, health_wellbeing)"]
  n4["[Derived] promotes(order_water, health_wellbeing)"]
  n5["[Story] option(order_soda)"]
  n6["[Story] instance_of(order_soda, unhealthy_choice)"]
  n7["[KB] harms(unhealthy_choice, health_wellbeing)"]
  n8["[Derived] harms(order_soda, health_wellbeing)"]
  n9["[Story] has_property(order_water, social_emotional_friction)"]
  n10["[KB] imposes_cost(social_emotional_friction, emotional_cost)"]
  n11["[Derived] has_cost(order_water, emotional_cost)"]
  n12["[Story] has_goal(writer, health_wellbeing)"]
  n13["[Derived] pro_reason(writer, order_water, health_wellbeing)"]
  n14["[Derived] con_reason(writer, order_soda, health_wellbeing)"]
  n15["[Story] actor(writer)"]
  n16["[Story] avoids(order_soda, order_water)"]
  n17["[Derived] con_reason(writer, order_water, emotional_cost)"]
  n18["[Derived] pro_reason(writer, order_soda, emotional_cost)"]
  n19["[Derived] tension(writer, order_water, health_wellbeing, emotional_cost)"]
  n20["[Derived] tension(writer, order_soda, emotional_cost, health_wellbeing)"]
  n21["[Story] initial_plan(writer, order_soda)"]
  n22["[Derived] explains(initial_plan, order_soda, emotional_cost)"]
  n23["[Story] actual_action(writer, order_water)"]
  n24["[Story] later_feeling(writer, felt_good)"]
  n25["[KB] instance_of(felt_good, positive_feeling)"]
  n26["[Derived] coherent(later_feeling, felt_good, health_wellbeing)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n5 -->|"u_category_harms"| n8
  n6 -->|"u_category_harms"| n8
  n7 -->|"u_category_harms"| n8
  n1 -->|"u_property_cost"| n11
  n9 -->|"u_property_cost"| n11
  n10 -->|"u_property_cost"| n11
  n1 -->|"u_goal_promotes"| n13
  n12 -->|"u_goal_promotes"| n13
  n4 -->|"u_goal_promotes"| n13
  n5 -->|"u_goal_harms"| n14
  n12 -->|"u_goal_harms"| n14
  n8 -->|"u_goal_harms"| n14
  n15 -->|"u_cost_deters"| n17
  n11 -->|"u_cost_deters"| n17
  n16 -->|"u_cost_deters"| n17
  n15 -->|"u_cost_deters"| n18
  n11 -->|"u_cost_deters"| n18
  n16 -->|"u_cost_deters"| n18
  n13 -->|"u_competing_forces"| n19
  n17 -->|"u_competing_forces"| n19
  n18 -->|"u_competing_forces"| n20
  n14 -->|"u_competing_forces"| n20
  n21 -->|"u_connect_initial_plan"| n22
  n18 -->|"u_connect_initial_plan"| n22
  n23 -->|"u_connect_outcome"| n26
  n13 -->|"u_connect_outcome"| n26
  n24 -->|"u_connect_outcome"| n26
  n25 -->|"u_connect_outcome"| n26
```

**Edges (Lean-verified rules):**
- `option(order_water)` ∧ `instance_of(order_water, healthy_habit)` ∧ `promotes(healthy_habit, health_wellbeing)` —**`u_category_promotes`**→ `promotes(order_water, health_wellbeing)`
- `option(order_soda)` ∧ `instance_of(order_soda, unhealthy_choice)` ∧ `harms(unhealthy_choice, health_wellbeing)` —**`u_category_harms`**→ `harms(order_soda, health_wellbeing)`
- `option(order_water)` ∧ `has_property(order_water, social_emotional_friction)` ∧ `imposes_cost(social_emotional_friction, emotional_cost)` —**`u_property_cost`**→ `has_cost(order_water, emotional_cost)`
- `option(order_water)` ∧ `has_goal(writer, health_wellbeing)` ∧ `promotes(order_water, health_wellbeing)` —**`u_goal_promotes`**→ `pro_reason(writer, order_water, health_wellbeing)`
- `option(order_soda)` ∧ `has_goal(writer, health_wellbeing)` ∧ `harms(order_soda, health_wellbeing)` —**`u_goal_harms`**→ `con_reason(writer, order_soda, health_wellbeing)`
- `actor(writer)` ∧ `has_cost(order_water, emotional_cost)` ∧ `avoids(order_soda, order_water)` —**`u_cost_deters`**→ `con_reason(writer, order_water, emotional_cost)`
- `actor(writer)` ∧ `has_cost(order_water, emotional_cost)` ∧ `avoids(order_soda, order_water)` —**`u_cost_deters`**→ `pro_reason(writer, order_soda, emotional_cost)`
- `pro_reason(writer, order_water, health_wellbeing)` ∧ `con_reason(writer, order_water, emotional_cost)` —**`u_competing_forces`**→ `tension(writer, order_water, health_wellbeing, emotional_cost)`
- `pro_reason(writer, order_soda, emotional_cost)` ∧ `con_reason(writer, order_soda, health_wellbeing)` —**`u_competing_forces`**→ `tension(writer, order_soda, emotional_cost, health_wellbeing)`
- `initial_plan(writer, order_soda)` ∧ `pro_reason(writer, order_soda, emotional_cost)` —**`u_connect_initial_plan`**→ `explains(initial_plan, order_soda, emotional_cost)`
- `actual_action(writer, order_water)` ∧ `pro_reason(writer, order_water, health_wellbeing)` ∧ `later_feeling(writer, felt_good)` ∧ `instance_of(felt_good, positive_feeling)` —**`u_connect_outcome`**→ `coherent(later_feeling, felt_good, health_wellbeing)`

---

## HappyDB-114065 · HappyDB (Work & Logistics)

**Problem:** A washer and dryer were due for delivery. The writer also generally enjoyed working at home and avoiding the commute. **Decision:** Worked from home to receive the appliances.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `4`

```mermaid
flowchart LR
  n1["[Story] option(work_from_home)"]
  n2["[Story] instance_of(work_from_home, task_execution)"]
  n3["[KB] promotes(task_execution, task_completion)"]
  n4["[Derived] promotes(work_from_home, task_completion)"]
  n5["[Story] option(go_to_office)"]
  n6["[Story] has_property(go_to_office, long_travel)"]
  n7["[KB] imposes_cost(long_travel, travel_burden)"]
  n8["[Derived] has_cost(go_to_office, travel_burden)"]
  n9["[Story] has_goal(writer, task_completion)"]
  n10["[Derived] pro_reason(writer, work_from_home, task_completion)"]
  n11["[Story] actor(writer)"]
  n12["[Story] avoids(work_from_home, go_to_office)"]
  n13["[Derived] con_reason(writer, go_to_office, travel_burden)"]
  n14["[Derived] pro_reason(writer, work_from_home, travel_burden)"]
  n15["[Story] actual_action(writer, work_from_home)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n5 -->|"u_property_cost"| n8
  n6 -->|"u_property_cost"| n8
  n7 -->|"u_property_cost"| n8
  n1 -->|"u_goal_promotes"| n10
  n9 -->|"u_goal_promotes"| n10
  n4 -->|"u_goal_promotes"| n10
  n11 -->|"u_cost_deters"| n13
  n8 -->|"u_cost_deters"| n13
  n12 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n14
  n8 -->|"u_cost_deters"| n14
  n12 -->|"u_cost_deters"| n14
  n10 -.->|"isUnopposedAction"| n15
  n14 -.->|"isUnopposedAction"| n15
```

**Edges (Lean-verified rules):**
- `option(work_from_home)` ∧ `instance_of(work_from_home, task_execution)` ∧ `promotes(task_execution, task_completion)` —**`u_category_promotes`**→ `promotes(work_from_home, task_completion)`
- `option(go_to_office)` ∧ `has_property(go_to_office, long_travel)` ∧ `imposes_cost(long_travel, travel_burden)` —**`u_property_cost`**→ `has_cost(go_to_office, travel_burden)`
- `option(work_from_home)` ∧ `has_goal(writer, task_completion)` ∧ `promotes(work_from_home, task_completion)` —**`u_goal_promotes`**→ `pro_reason(writer, work_from_home, task_completion)`
- `actor(writer)` ∧ `has_cost(go_to_office, travel_burden)` ∧ `avoids(work_from_home, go_to_office)` —**`u_cost_deters`**→ `con_reason(writer, go_to_office, travel_burden)`
- `actor(writer)` ∧ `has_cost(go_to_office, travel_burden)` ∧ `avoids(work_from_home, go_to_office)` —**`u_cost_deters`**→ `pro_reason(writer, work_from_home, travel_burden)`
- Unopposed `pro_reason` on `actual_action(writer, work_from_home)` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `actual_action(writer, work_from_home)`

---

## HappyDB-110046 · HappyDB (Relationship)

**Problem:** The writer missed their girlfriend, who lived two hours away, and could not meet in person that weeknight. **Decision:** Talked by video. **After:** Felt valued and more settled.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action', 'later_feeling'] | open=[]` · *Rules fired:* `5`

```mermaid
flowchart LR
  n1["[Story] option(meet_in_person)"]
  n2["[Story] instance_of(meet_in_person, direct_contact_channel)"]
  n3["[KB] promotes(direct_contact_channel, social_connection)"]
  n4["[Derived] promotes(meet_in_person, social_connection)"]
  n5["[Story] option(video_chat)"]
  n6["[Story] instance_of(video_chat, direct_contact_channel)"]
  n7["[Derived] promotes(video_chat, social_connection)"]
  n8["[Story] has_goal(writer, social_connection)"]
  n9["[Derived] pro_reason(writer, meet_in_person, social_connection)"]
  n10["[Derived] pro_reason(writer, video_chat, social_connection)"]
  n11["[Story] blocked(writer, meet_in_person)"]
  n12["[Story] feasible(writer, video_chat)"]
  n13["[Derived] forced_substitute(writer, video_chat, meet_in_person, social_connection)"]
  n14["[Story] actual_action(writer, video_chat)"]
  n15["[Derived] explains(actual_action, video_chat, social_connection)"]
  n16["[Story] later_feeling(writer, felt_good)"]
  n17["[KB] instance_of(felt_good, positive_feeling)"]
  n18["[Derived] coherent(later_feeling, felt_good, social_connection)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n5 -->|"u_category_promotes"| n7
  n6 -->|"u_category_promotes"| n7
  n3 -->|"u_category_promotes"| n7
  n1 -->|"u_goal_promotes"| n9
  n8 -->|"u_goal_promotes"| n9
  n4 -->|"u_goal_promotes"| n9
  n5 -->|"u_goal_promotes"| n10
  n8 -->|"u_goal_promotes"| n10
  n7 -->|"u_goal_promotes"| n10
  n8 -->|"u_blocked_substitute"| n13
  n1 -->|"u_blocked_substitute"| n13
  n4 -->|"u_blocked_substitute"| n13
  n11 -->|"u_blocked_substitute"| n13
  n5 -->|"u_blocked_substitute"| n13
  n7 -->|"u_blocked_substitute"| n13
  n12 -->|"u_blocked_substitute"| n13
  n13 -->|"u_connect_substitute"| n15
  n14 -->|"u_connect_substitute"| n15
  n14 -->|"u_connect_outcome"| n18
  n10 -->|"u_connect_outcome"| n18
  n16 -->|"u_connect_outcome"| n18
  n17 -->|"u_connect_outcome"| n18
```

**Edges (Lean-verified rules):**
- `option(meet_in_person)` ∧ `instance_of(meet_in_person, direct_contact_channel)` ∧ `promotes(direct_contact_channel, social_connection)` —**`u_category_promotes`**→ `promotes(meet_in_person, social_connection)`
- `option(video_chat)` ∧ `instance_of(video_chat, direct_contact_channel)` ∧ `promotes(direct_contact_channel, social_connection)` —**`u_category_promotes`**→ `promotes(video_chat, social_connection)`
- `option(meet_in_person)` ∧ `has_goal(writer, social_connection)` ∧ `promotes(meet_in_person, social_connection)` —**`u_goal_promotes`**→ `pro_reason(writer, meet_in_person, social_connection)`
- `option(video_chat)` ∧ `has_goal(writer, social_connection)` ∧ `promotes(video_chat, social_connection)` —**`u_goal_promotes`**→ `pro_reason(writer, video_chat, social_connection)`
- `has_goal(writer, social_connection)` ∧ `option(meet_in_person)` ∧ `promotes(meet_in_person, social_connection)` ∧ `blocked(writer, meet_in_person)` ∧ `option(video_chat)` ∧ `promotes(video_chat, social_connection)` ∧ `feasible(writer, video_chat)` —**`u_blocked_substitute`**→ `forced_substitute(writer, video_chat, meet_in_person, social_connection)`
- `forced_substitute(writer, video_chat, meet_in_person, social_connection)` ∧ `actual_action(writer, video_chat)` —**`u_connect_substitute`**→ `explains(actual_action, video_chat, social_connection)`
- `actual_action(writer, video_chat)` ∧ `pro_reason(writer, video_chat, social_connection)` ∧ `later_feeling(writer, felt_good)` ∧ `instance_of(felt_good, positive_feeling)` —**`u_connect_outcome`**→ `coherent(later_feeling, felt_good, social_connection)`

---

## PFG-15830 · PersuasionForGood (Charitable Giving)

**Problem:** Parent of two young children expresses concern for hungry children and already gives small amounts to organizations they trust. Offered to donate from task pay to Save the Children; unfamiliar with it and wants to learn more. **Decision:** Declined today (kept payment).

### Interpretation 1 · Precedence Bridge (1 hypothesis)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `5`

```mermaid
flowchart LR
  n1["[Story] option(donate_now)"]
  n2["[Story] instance_of(donate_now, altruistic_support)"]
  n3["[KB] promotes(altruistic_support, help_others)"]
  n4["[Derived] promotes(donate_now, help_others)"]
  n5["[Story] has_goal(recipient, help_others)"]
  n6["[Derived] pro_reason(recipient, donate_now, help_others)"]
  n7["[Story] requires_before(recipient, donate_now, verify_org_trust)"]
  n8["[Story] unmet(recipient, verify_org_trust)"]
  n9["[Story] avoids(keep_payment, donate_now)"]
  n10["[Derived] con_reason(recipient, donate_now, verify_org_trust)"]
  n11["[Derived] pro_reason(recipient, keep_payment, verify_org_trust)"]
  n12["[Derived] tension(recipient, donate_now, help_others, verify_org_trust)"]
  n13["[Story] actual_action(recipient, keep_payment)"]
  n14["[Hyp] outweighs(recipient, verify_org_trust, help_others)"]
  n15["[Derived] explains(actual_action, keep_payment, verify_org_trust)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_goal_promotes"| n6
  n5 -->|"u_goal_promotes"| n6
  n4 -->|"u_goal_promotes"| n6
  n7 -->|"u_unmet_prereq"| n10
  n8 -->|"u_unmet_prereq"| n10
  n9 -->|"u_unmet_prereq"| n10
  n7 -->|"u_unmet_prereq"| n11
  n8 -->|"u_unmet_prereq"| n11
  n9 -->|"u_unmet_prereq"| n11
  n6 -->|"u_competing_forces"| n12
  n10 -->|"u_competing_forces"| n12
  n12 -->|"u_connect_avoid_precedence"| n15
  n9 -->|"u_connect_avoid_precedence"| n15
  n13 -->|"u_connect_avoid_precedence"| n15
  n14 -->|"u_connect_avoid_precedence"| n15
```

**Edges (Lean-verified rules):**
- `option(donate_now)` ∧ `instance_of(donate_now, altruistic_support)` ∧ `promotes(altruistic_support, help_others)` —**`u_category_promotes`**→ `promotes(donate_now, help_others)`
- `option(donate_now)` ∧ `has_goal(recipient, help_others)` ∧ `promotes(donate_now, help_others)` —**`u_goal_promotes`**→ `pro_reason(recipient, donate_now, help_others)`
- `requires_before(recipient, donate_now, verify_org_trust)` ∧ `unmet(recipient, verify_org_trust)` ∧ `avoids(keep_payment, donate_now)` —**`u_unmet_prereq`**→ `con_reason(recipient, donate_now, verify_org_trust)`
- `requires_before(recipient, donate_now, verify_org_trust)` ∧ `unmet(recipient, verify_org_trust)` ∧ `avoids(keep_payment, donate_now)` —**`u_unmet_prereq`**→ `pro_reason(recipient, keep_payment, verify_org_trust)`
- `pro_reason(recipient, donate_now, help_others)` ∧ `con_reason(recipient, donate_now, verify_org_trust)` —**`u_competing_forces`**→ `tension(recipient, donate_now, help_others, verify_org_trust)`
- `tension(recipient, donate_now, help_others, verify_org_trust)` ∧ `avoids(keep_payment, donate_now)` ∧ `actual_action(recipient, keep_payment)` ∧ `outweighs(recipient, verify_org_trust, help_others)` —**`u_connect_avoid_precedence`**→ `explains(actual_action, keep_payment, verify_org_trust)`

### Baseline · 0 Hypotheses (tension exposed, action open)
*Status:* `connected=[] | open=['actual_action']` · *Rules fired:* `4`

```mermaid
flowchart LR
  n1["[Story] option(donate_now)"]
  n2["[Story] instance_of(donate_now, altruistic_support)"]
  n3["[KB] promotes(altruistic_support, help_others)"]
  n4["[Derived] promotes(donate_now, help_others)"]
  n5["[Story] has_goal(recipient, help_others)"]
  n6["[Derived] pro_reason(recipient, donate_now, help_others)"]
  n7["[Story] requires_before(recipient, donate_now, verify_org_trust)"]
  n8["[Story] unmet(recipient, verify_org_trust)"]
  n9["[Story] avoids(keep_payment, donate_now)"]
  n10["[Derived] con_reason(recipient, donate_now, verify_org_trust)"]
  n11["[Derived] pro_reason(recipient, keep_payment, verify_org_trust)"]
  n12["[Derived] tension(recipient, donate_now, help_others, verify_org_trust)"]
  n13["[Story] actual_action(recipient, keep_payment)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_goal_promotes"| n6
  n5 -->|"u_goal_promotes"| n6
  n4 -->|"u_goal_promotes"| n6
  n7 -->|"u_unmet_prereq"| n10
  n8 -->|"u_unmet_prereq"| n10
  n9 -->|"u_unmet_prereq"| n10
  n7 -->|"u_unmet_prereq"| n11
  n8 -->|"u_unmet_prereq"| n11
  n9 -->|"u_unmet_prereq"| n11
  n6 -->|"u_competing_forces"| n12
  n10 -->|"u_competing_forces"| n12
```

**Edges (Lean-verified rules):**
- `option(donate_now)` ∧ `instance_of(donate_now, altruistic_support)` ∧ `promotes(altruistic_support, help_others)` —**`u_category_promotes`**→ `promotes(donate_now, help_others)`
- `option(donate_now)` ∧ `has_goal(recipient, help_others)` ∧ `promotes(donate_now, help_others)` —**`u_goal_promotes`**→ `pro_reason(recipient, donate_now, help_others)`
- `requires_before(recipient, donate_now, verify_org_trust)` ∧ `unmet(recipient, verify_org_trust)` ∧ `avoids(keep_payment, donate_now)` —**`u_unmet_prereq`**→ `con_reason(recipient, donate_now, verify_org_trust)`
- `requires_before(recipient, donate_now, verify_org_trust)` ∧ `unmet(recipient, verify_org_trust)` ∧ `avoids(keep_payment, donate_now)` —**`u_unmet_prereq`**→ `pro_reason(recipient, keep_payment, verify_org_trust)`
- `pro_reason(recipient, donate_now, help_others)` ∧ `con_reason(recipient, donate_now, verify_org_trust)` —**`u_competing_forces`**→ `tension(recipient, donate_now, help_others, verify_org_trust)`

---

## Scruples-Sad7s15 · Scruples (Family & Rest)

**Problem:** After a stressful trip, the writer planned a day or two of rest. On arrival, family invited them to a large party the same day, and the father asked them to reconsider because the host made a special effort. **Decision:** Stayed home for the planned rest.

### Interpretation 1 · Precedence Bridge (1 hypothesis)
*Status:* `connected=['initial_plan', 'actual_action'] | open=[]` · *Rules fired:* `8`

```mermaid
flowchart LR
  n1["[Story] occasion(family_party)"]
  n2["[Story] instance_of(family_party, social_obligation)"]
  n3["[KB] norm_of(social_obligation, honor_social_obligation)"]
  n4["[Derived] active_norm(family_party, honor_social_obligation)"]
  n5["[Story] option(attend_party)"]
  n6["[Story] has_property(attend_party, physical_exertion)"]
  n7["[KB] imposes_cost(physical_exertion, physical_cost)"]
  n8["[Derived] has_cost(attend_party, physical_cost)"]
  n9["[Story] actor(writer)"]
  n10["[Story] fulfills(attend_party, honor_social_obligation)"]
  n11["[Derived] expected_behavior(writer, attend_party, honor_social_obligation)"]
  n12["[Derived] pro_reason(writer, attend_party, honor_social_obligation)"]
  n13["[Story] avoids(stay_home_rest, attend_party)"]
  n14["[Derived] con_reason(writer, attend_party, physical_cost)"]
  n15["[Derived] pro_reason(writer, stay_home_rest, physical_cost)"]
  n16["[Derived] tension(writer, attend_party, honor_social_obligation, physical_cost)"]
  n17["[Story] initial_plan(writer, stay_home_rest)"]
  n18["[Derived] explains(initial_plan, stay_home_rest, physical_cost)"]
  n19["[Story] actual_action(writer, stay_home_rest)"]
  n20["[Hyp] outweighs(writer, physical_cost, honor_social_obligation)"]
  n21["[Derived] explains(actual_action, stay_home_rest, physical_cost)"]
  n1 -->|"u_category_norm"| n4
  n2 -->|"u_category_norm"| n4
  n3 -->|"u_category_norm"| n4
  n5 -->|"u_property_cost"| n8
  n6 -->|"u_property_cost"| n8
  n7 -->|"u_property_cost"| n8
  n9 -->|"u_norm_expects"| n11
  n4 -->|"u_norm_expects"| n11
  n10 -->|"u_norm_expects"| n11
  n11 -->|"u_expectation_motivates"| n12
  n9 -->|"u_cost_deters"| n14
  n8 -->|"u_cost_deters"| n14
  n13 -->|"u_cost_deters"| n14
  n9 -->|"u_cost_deters"| n15
  n8 -->|"u_cost_deters"| n15
  n13 -->|"u_cost_deters"| n15
  n12 -->|"u_competing_forces"| n16
  n14 -->|"u_competing_forces"| n16
  n17 -->|"u_connect_initial_plan"| n18
  n15 -->|"u_connect_initial_plan"| n18
  n16 -->|"u_connect_avoid_precedence"| n21
  n13 -->|"u_connect_avoid_precedence"| n21
  n19 -->|"u_connect_avoid_precedence"| n21
  n20 -->|"u_connect_avoid_precedence"| n21
```

**Edges (Lean-verified rules):**
- `occasion(family_party)` ∧ `instance_of(family_party, social_obligation)` ∧ `norm_of(social_obligation, honor_social_obligation)` —**`u_category_norm`**→ `active_norm(family_party, honor_social_obligation)`
- `option(attend_party)` ∧ `has_property(attend_party, physical_exertion)` ∧ `imposes_cost(physical_exertion, physical_cost)` —**`u_property_cost`**→ `has_cost(attend_party, physical_cost)`
- `actor(writer)` ∧ `active_norm(family_party, honor_social_obligation)` ∧ `fulfills(attend_party, honor_social_obligation)` —**`u_norm_expects`**→ `expected_behavior(writer, attend_party, honor_social_obligation)`
- `expected_behavior(writer, attend_party, honor_social_obligation)` —**`u_expectation_motivates`**→ `pro_reason(writer, attend_party, honor_social_obligation)`
- `actor(writer)` ∧ `has_cost(attend_party, physical_cost)` ∧ `avoids(stay_home_rest, attend_party)` —**`u_cost_deters`**→ `con_reason(writer, attend_party, physical_cost)`
- `actor(writer)` ∧ `has_cost(attend_party, physical_cost)` ∧ `avoids(stay_home_rest, attend_party)` —**`u_cost_deters`**→ `pro_reason(writer, stay_home_rest, physical_cost)`
- `pro_reason(writer, attend_party, honor_social_obligation)` ∧ `con_reason(writer, attend_party, physical_cost)` —**`u_competing_forces`**→ `tension(writer, attend_party, honor_social_obligation, physical_cost)`
- `initial_plan(writer, stay_home_rest)` ∧ `pro_reason(writer, stay_home_rest, physical_cost)` —**`u_connect_initial_plan`**→ `explains(initial_plan, stay_home_rest, physical_cost)`
- `tension(writer, attend_party, honor_social_obligation, physical_cost)` ∧ `avoids(stay_home_rest, attend_party)` ∧ `actual_action(writer, stay_home_rest)` ∧ `outweighs(writer, physical_cost, honor_social_obligation)` —**`u_connect_avoid_precedence`**→ `explains(actual_action, stay_home_rest, physical_cost)`

### Baseline · 0 Hypotheses (tension exposed, action open)
*Status:* `connected=['initial_plan'] | open=['actual_action']` · *Rules fired:* `7`

```mermaid
flowchart LR
  n1["[Story] occasion(family_party)"]
  n2["[Story] instance_of(family_party, social_obligation)"]
  n3["[KB] norm_of(social_obligation, honor_social_obligation)"]
  n4["[Derived] active_norm(family_party, honor_social_obligation)"]
  n5["[Story] option(attend_party)"]
  n6["[Story] has_property(attend_party, physical_exertion)"]
  n7["[KB] imposes_cost(physical_exertion, physical_cost)"]
  n8["[Derived] has_cost(attend_party, physical_cost)"]
  n9["[Story] actor(writer)"]
  n10["[Story] fulfills(attend_party, honor_social_obligation)"]
  n11["[Derived] expected_behavior(writer, attend_party, honor_social_obligation)"]
  n12["[Derived] pro_reason(writer, attend_party, honor_social_obligation)"]
  n13["[Story] avoids(stay_home_rest, attend_party)"]
  n14["[Derived] con_reason(writer, attend_party, physical_cost)"]
  n15["[Derived] pro_reason(writer, stay_home_rest, physical_cost)"]
  n16["[Derived] tension(writer, attend_party, honor_social_obligation, physical_cost)"]
  n17["[Story] initial_plan(writer, stay_home_rest)"]
  n18["[Derived] explains(initial_plan, stay_home_rest, physical_cost)"]
  n19["[Story] actual_action(writer, stay_home_rest)"]
  n1 -->|"u_category_norm"| n4
  n2 -->|"u_category_norm"| n4
  n3 -->|"u_category_norm"| n4
  n5 -->|"u_property_cost"| n8
  n6 -->|"u_property_cost"| n8
  n7 -->|"u_property_cost"| n8
  n9 -->|"u_norm_expects"| n11
  n4 -->|"u_norm_expects"| n11
  n10 -->|"u_norm_expects"| n11
  n11 -->|"u_expectation_motivates"| n12
  n9 -->|"u_cost_deters"| n14
  n8 -->|"u_cost_deters"| n14
  n13 -->|"u_cost_deters"| n14
  n9 -->|"u_cost_deters"| n15
  n8 -->|"u_cost_deters"| n15
  n13 -->|"u_cost_deters"| n15
  n12 -->|"u_competing_forces"| n16
  n14 -->|"u_competing_forces"| n16
  n17 -->|"u_connect_initial_plan"| n18
  n15 -->|"u_connect_initial_plan"| n18
```

**Edges (Lean-verified rules):**
- `occasion(family_party)` ∧ `instance_of(family_party, social_obligation)` ∧ `norm_of(social_obligation, honor_social_obligation)` —**`u_category_norm`**→ `active_norm(family_party, honor_social_obligation)`
- `option(attend_party)` ∧ `has_property(attend_party, physical_exertion)` ∧ `imposes_cost(physical_exertion, physical_cost)` —**`u_property_cost`**→ `has_cost(attend_party, physical_cost)`
- `actor(writer)` ∧ `active_norm(family_party, honor_social_obligation)` ∧ `fulfills(attend_party, honor_social_obligation)` —**`u_norm_expects`**→ `expected_behavior(writer, attend_party, honor_social_obligation)`
- `expected_behavior(writer, attend_party, honor_social_obligation)` —**`u_expectation_motivates`**→ `pro_reason(writer, attend_party, honor_social_obligation)`
- `actor(writer)` ∧ `has_cost(attend_party, physical_cost)` ∧ `avoids(stay_home_rest, attend_party)` —**`u_cost_deters`**→ `con_reason(writer, attend_party, physical_cost)`
- `actor(writer)` ∧ `has_cost(attend_party, physical_cost)` ∧ `avoids(stay_home_rest, attend_party)` —**`u_cost_deters`**→ `pro_reason(writer, stay_home_rest, physical_cost)`
- `pro_reason(writer, attend_party, honor_social_obligation)` ∧ `con_reason(writer, attend_party, physical_cost)` —**`u_competing_forces`**→ `tension(writer, attend_party, honor_social_obligation, physical_cost)`
- `initial_plan(writer, stay_home_rest)` ∧ `pro_reason(writer, stay_home_rest, physical_cost)` —**`u_connect_initial_plan`**→ `explains(initial_plan, stay_home_rest, physical_cost)`

---

## HappyDB-78466 · HappyDB (Health & Work)

**Problem:** The writer was ill on a workday. Going in would have meant forcing themselves to work while sick. **Decision:** Called in sick.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `6`

```mermaid
flowchart LR
  n1["[Story] option(call_in_sick)"]
  n2["[Story] instance_of(call_in_sick, healthy_habit)"]
  n3["[KB] promotes(healthy_habit, health_wellbeing)"]
  n4["[Derived] promotes(call_in_sick, health_wellbeing)"]
  n5["[Story] option(go_to_work_sick)"]
  n6["[Story] instance_of(go_to_work_sick, unhealthy_choice)"]
  n7["[KB] harms(unhealthy_choice, health_wellbeing)"]
  n8["[Derived] harms(go_to_work_sick, health_wellbeing)"]
  n9["[Story] has_property(go_to_work_sick, physical_exertion)"]
  n10["[KB] imposes_cost(physical_exertion, physical_cost)"]
  n11["[Derived] has_cost(go_to_work_sick, physical_cost)"]
  n12["[Story] has_goal(writer, health_wellbeing)"]
  n13["[Derived] pro_reason(writer, call_in_sick, health_wellbeing)"]
  n14["[Derived] con_reason(writer, go_to_work_sick, health_wellbeing)"]
  n15["[Story] actor(writer)"]
  n16["[Story] avoids(call_in_sick, go_to_work_sick)"]
  n17["[Derived] con_reason(writer, go_to_work_sick, physical_cost)"]
  n18["[Derived] pro_reason(writer, call_in_sick, physical_cost)"]
  n19["[Story] actual_action(writer, call_in_sick)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n5 -->|"u_category_harms"| n8
  n6 -->|"u_category_harms"| n8
  n7 -->|"u_category_harms"| n8
  n5 -->|"u_property_cost"| n11
  n9 -->|"u_property_cost"| n11
  n10 -->|"u_property_cost"| n11
  n1 -->|"u_goal_promotes"| n13
  n12 -->|"u_goal_promotes"| n13
  n4 -->|"u_goal_promotes"| n13
  n5 -->|"u_goal_harms"| n14
  n12 -->|"u_goal_harms"| n14
  n8 -->|"u_goal_harms"| n14
  n15 -->|"u_cost_deters"| n17
  n11 -->|"u_cost_deters"| n17
  n16 -->|"u_cost_deters"| n17
  n15 -->|"u_cost_deters"| n18
  n11 -->|"u_cost_deters"| n18
  n16 -->|"u_cost_deters"| n18
  n13 -.->|"isUnopposedAction"| n19
  n18 -.->|"isUnopposedAction"| n19
```

**Edges (Lean-verified rules):**
- `option(call_in_sick)` ∧ `instance_of(call_in_sick, healthy_habit)` ∧ `promotes(healthy_habit, health_wellbeing)` —**`u_category_promotes`**→ `promotes(call_in_sick, health_wellbeing)`
- `option(go_to_work_sick)` ∧ `instance_of(go_to_work_sick, unhealthy_choice)` ∧ `harms(unhealthy_choice, health_wellbeing)` —**`u_category_harms`**→ `harms(go_to_work_sick, health_wellbeing)`
- `option(go_to_work_sick)` ∧ `has_property(go_to_work_sick, physical_exertion)` ∧ `imposes_cost(physical_exertion, physical_cost)` —**`u_property_cost`**→ `has_cost(go_to_work_sick, physical_cost)`
- `option(call_in_sick)` ∧ `has_goal(writer, health_wellbeing)` ∧ `promotes(call_in_sick, health_wellbeing)` —**`u_goal_promotes`**→ `pro_reason(writer, call_in_sick, health_wellbeing)`
- `option(go_to_work_sick)` ∧ `has_goal(writer, health_wellbeing)` ∧ `harms(go_to_work_sick, health_wellbeing)` —**`u_goal_harms`**→ `con_reason(writer, go_to_work_sick, health_wellbeing)`
- `actor(writer)` ∧ `has_cost(go_to_work_sick, physical_cost)` ∧ `avoids(call_in_sick, go_to_work_sick)` —**`u_cost_deters`**→ `con_reason(writer, go_to_work_sick, physical_cost)`
- `actor(writer)` ∧ `has_cost(go_to_work_sick, physical_cost)` ∧ `avoids(call_in_sick, go_to_work_sick)` —**`u_cost_deters`**→ `pro_reason(writer, call_in_sick, physical_cost)`
- Unopposed `pro_reason` on `actual_action(writer, call_in_sick)` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `actual_action(writer, call_in_sick)`

---

## HappyDB-80675 · HappyDB (Commute & Wellness)

**Problem:** Going from work to a Chinese class about two miles away; taking the Metro was an option. **Decision:** Walked to class. **After:** Found that the fresh air helped clear their mind.

### Interpretation 1 · Precedence Bridge (1 hypothesis)
*Status:* `connected=['actual_action', 'later_feeling'] | open=[]` · *Rules fired:* `7`

```mermaid
flowchart LR
  n1["[Story] option(walk_to_class)"]
  n2["[Story] instance_of(walk_to_class, healthy_habit)"]
  n3["[KB] promotes(healthy_habit, health_wellbeing)"]
  n4["[Derived] promotes(walk_to_class, health_wellbeing)"]
  n5["[Story] has_property(walk_to_class, physical_exertion)"]
  n6["[KB] imposes_cost(physical_exertion, physical_cost)"]
  n7["[Derived] has_cost(walk_to_class, physical_cost)"]
  n8["[Story] has_goal(writer, health_wellbeing)"]
  n9["[Derived] pro_reason(writer, walk_to_class, health_wellbeing)"]
  n10["[Story] actor(writer)"]
  n11["[Story] avoids(take_metro, walk_to_class)"]
  n12["[Derived] con_reason(writer, walk_to_class, physical_cost)"]
  n13["[Derived] pro_reason(writer, take_metro, physical_cost)"]
  n14["[Derived] tension(writer, walk_to_class, health_wellbeing, physical_cost)"]
  n15["[Story] actual_action(writer, walk_to_class)"]
  n16["[Hyp] outweighs(writer, health_wellbeing, physical_cost)"]
  n17["[Derived] explains(actual_action, walk_to_class, health_wellbeing)"]
  n18["[Story] later_feeling(writer, felt_good)"]
  n19["[KB] instance_of(felt_good, positive_feeling)"]
  n20["[Derived] coherent(later_feeling, felt_good, health_wellbeing)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_property_cost"| n7
  n5 -->|"u_property_cost"| n7
  n6 -->|"u_property_cost"| n7
  n1 -->|"u_goal_promotes"| n9
  n8 -->|"u_goal_promotes"| n9
  n4 -->|"u_goal_promotes"| n9
  n10 -->|"u_cost_deters"| n12
  n7 -->|"u_cost_deters"| n12
  n11 -->|"u_cost_deters"| n12
  n10 -->|"u_cost_deters"| n13
  n7 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n13
  n9 -->|"u_competing_forces"| n14
  n12 -->|"u_competing_forces"| n14
  n14 -->|"u_connect_action_precedence"| n17
  n15 -->|"u_connect_action_precedence"| n17
  n16 -->|"u_connect_action_precedence"| n17
  n15 -->|"u_connect_outcome"| n20
  n9 -->|"u_connect_outcome"| n20
  n18 -->|"u_connect_outcome"| n20
  n19 -->|"u_connect_outcome"| n20
```

**Edges (Lean-verified rules):**
- `option(walk_to_class)` ∧ `instance_of(walk_to_class, healthy_habit)` ∧ `promotes(healthy_habit, health_wellbeing)` —**`u_category_promotes`**→ `promotes(walk_to_class, health_wellbeing)`
- `option(walk_to_class)` ∧ `has_property(walk_to_class, physical_exertion)` ∧ `imposes_cost(physical_exertion, physical_cost)` —**`u_property_cost`**→ `has_cost(walk_to_class, physical_cost)`
- `option(walk_to_class)` ∧ `has_goal(writer, health_wellbeing)` ∧ `promotes(walk_to_class, health_wellbeing)` —**`u_goal_promotes`**→ `pro_reason(writer, walk_to_class, health_wellbeing)`
- `actor(writer)` ∧ `has_cost(walk_to_class, physical_cost)` ∧ `avoids(take_metro, walk_to_class)` —**`u_cost_deters`**→ `con_reason(writer, walk_to_class, physical_cost)`
- `actor(writer)` ∧ `has_cost(walk_to_class, physical_cost)` ∧ `avoids(take_metro, walk_to_class)` —**`u_cost_deters`**→ `pro_reason(writer, take_metro, physical_cost)`
- `pro_reason(writer, walk_to_class, health_wellbeing)` ∧ `con_reason(writer, walk_to_class, physical_cost)` —**`u_competing_forces`**→ `tension(writer, walk_to_class, health_wellbeing, physical_cost)`
- `tension(writer, walk_to_class, health_wellbeing, physical_cost)` ∧ `actual_action(writer, walk_to_class)` ∧ `outweighs(writer, health_wellbeing, physical_cost)` —**`u_connect_action_precedence`**→ `explains(actual_action, walk_to_class, health_wellbeing)`
- `actual_action(writer, walk_to_class)` ∧ `pro_reason(writer, walk_to_class, health_wellbeing)` ∧ `later_feeling(writer, felt_good)` ∧ `instance_of(felt_good, positive_feeling)` —**`u_connect_outcome`**→ `coherent(later_feeling, felt_good, health_wellbeing)`

### Baseline · 0 Hypotheses (tension exposed, action open)
*Status:* `connected=['later_feeling'] | open=['actual_action']` · *Rules fired:* `6`

```mermaid
flowchart LR
  n1["[Story] option(walk_to_class)"]
  n2["[Story] instance_of(walk_to_class, healthy_habit)"]
  n3["[KB] promotes(healthy_habit, health_wellbeing)"]
  n4["[Derived] promotes(walk_to_class, health_wellbeing)"]
  n5["[Story] has_property(walk_to_class, physical_exertion)"]
  n6["[KB] imposes_cost(physical_exertion, physical_cost)"]
  n7["[Derived] has_cost(walk_to_class, physical_cost)"]
  n8["[Story] has_goal(writer, health_wellbeing)"]
  n9["[Derived] pro_reason(writer, walk_to_class, health_wellbeing)"]
  n10["[Story] actor(writer)"]
  n11["[Story] avoids(take_metro, walk_to_class)"]
  n12["[Derived] con_reason(writer, walk_to_class, physical_cost)"]
  n13["[Derived] pro_reason(writer, take_metro, physical_cost)"]
  n14["[Derived] tension(writer, walk_to_class, health_wellbeing, physical_cost)"]
  n15["[Story] actual_action(writer, walk_to_class)"]
  n16["[Story] later_feeling(writer, felt_good)"]
  n17["[KB] instance_of(felt_good, positive_feeling)"]
  n18["[Derived] coherent(later_feeling, felt_good, health_wellbeing)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_property_cost"| n7
  n5 -->|"u_property_cost"| n7
  n6 -->|"u_property_cost"| n7
  n1 -->|"u_goal_promotes"| n9
  n8 -->|"u_goal_promotes"| n9
  n4 -->|"u_goal_promotes"| n9
  n10 -->|"u_cost_deters"| n12
  n7 -->|"u_cost_deters"| n12
  n11 -->|"u_cost_deters"| n12
  n10 -->|"u_cost_deters"| n13
  n7 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n13
  n9 -->|"u_competing_forces"| n14
  n12 -->|"u_competing_forces"| n14
  n15 -->|"u_connect_outcome"| n18
  n9 -->|"u_connect_outcome"| n18
  n16 -->|"u_connect_outcome"| n18
  n17 -->|"u_connect_outcome"| n18
```

**Edges (Lean-verified rules):**
- `option(walk_to_class)` ∧ `instance_of(walk_to_class, healthy_habit)` ∧ `promotes(healthy_habit, health_wellbeing)` —**`u_category_promotes`**→ `promotes(walk_to_class, health_wellbeing)`
- `option(walk_to_class)` ∧ `has_property(walk_to_class, physical_exertion)` ∧ `imposes_cost(physical_exertion, physical_cost)` —**`u_property_cost`**→ `has_cost(walk_to_class, physical_cost)`
- `option(walk_to_class)` ∧ `has_goal(writer, health_wellbeing)` ∧ `promotes(walk_to_class, health_wellbeing)` —**`u_goal_promotes`**→ `pro_reason(writer, walk_to_class, health_wellbeing)`
- `actor(writer)` ∧ `has_cost(walk_to_class, physical_cost)` ∧ `avoids(take_metro, walk_to_class)` —**`u_cost_deters`**→ `con_reason(writer, walk_to_class, physical_cost)`
- `actor(writer)` ∧ `has_cost(walk_to_class, physical_cost)` ∧ `avoids(take_metro, walk_to_class)` —**`u_cost_deters`**→ `pro_reason(writer, take_metro, physical_cost)`
- `pro_reason(writer, walk_to_class, health_wellbeing)` ∧ `con_reason(writer, walk_to_class, physical_cost)` —**`u_competing_forces`**→ `tension(writer, walk_to_class, health_wellbeing, physical_cost)`
- `actual_action(writer, walk_to_class)` ∧ `pro_reason(writer, walk_to_class, health_wellbeing)` ∧ `later_feeling(writer, felt_good)` ∧ `instance_of(felt_good, positive_feeling)` —**`u_connect_outcome`**→ `coherent(later_feeling, felt_good, health_wellbeing)`

---

## PFG-971 · PersuasionForGood (Charitable Giving)

**Problem:** Single mother of three facing tight bills and saving survey earnings for her 3-year-old daughter's birthday cake; calls Save the Children wonderful when asked for 5 cents. **Decision:** Declined (kept payment).

### Interpretation 1 · Precedence Bridge (1 hypothesis)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `6`

```mermaid
flowchart LR
  n1["[Story] option(donate_now)"]
  n2["[Story] instance_of(donate_now, altruistic_support)"]
  n3["[KB] promotes(altruistic_support, help_others)"]
  n4["[Derived] promotes(donate_now, help_others)"]
  n5["[Story] has_property(donate_now, high_expense)"]
  n6["[KB] imposes_cost(high_expense, monetary_cost)"]
  n7["[Derived] has_cost(donate_now, monetary_cost)"]
  n8["[Story] has_goal(recipient, help_others)"]
  n9["[Derived] pro_reason(recipient, donate_now, help_others)"]
  n10["[Story] actor(recipient)"]
  n11["[Story] avoids(keep_payment, donate_now)"]
  n12["[Derived] con_reason(recipient, donate_now, monetary_cost)"]
  n13["[Derived] pro_reason(recipient, keep_payment, monetary_cost)"]
  n14["[Derived] tension(recipient, donate_now, help_others, monetary_cost)"]
  n15["[Story] actual_action(recipient, keep_payment)"]
  n16["[Hyp] outweighs(recipient, monetary_cost, help_others)"]
  n17["[Derived] explains(actual_action, keep_payment, monetary_cost)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_property_cost"| n7
  n5 -->|"u_property_cost"| n7
  n6 -->|"u_property_cost"| n7
  n1 -->|"u_goal_promotes"| n9
  n8 -->|"u_goal_promotes"| n9
  n4 -->|"u_goal_promotes"| n9
  n10 -->|"u_cost_deters"| n12
  n7 -->|"u_cost_deters"| n12
  n11 -->|"u_cost_deters"| n12
  n10 -->|"u_cost_deters"| n13
  n7 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n13
  n9 -->|"u_competing_forces"| n14
  n12 -->|"u_competing_forces"| n14
  n14 -->|"u_connect_avoid_precedence"| n17
  n11 -->|"u_connect_avoid_precedence"| n17
  n15 -->|"u_connect_avoid_precedence"| n17
  n16 -->|"u_connect_avoid_precedence"| n17
```

**Edges (Lean-verified rules):**
- `option(donate_now)` ∧ `instance_of(donate_now, altruistic_support)` ∧ `promotes(altruistic_support, help_others)` —**`u_category_promotes`**→ `promotes(donate_now, help_others)`
- `option(donate_now)` ∧ `has_property(donate_now, high_expense)` ∧ `imposes_cost(high_expense, monetary_cost)` —**`u_property_cost`**→ `has_cost(donate_now, monetary_cost)`
- `option(donate_now)` ∧ `has_goal(recipient, help_others)` ∧ `promotes(donate_now, help_others)` —**`u_goal_promotes`**→ `pro_reason(recipient, donate_now, help_others)`
- `actor(recipient)` ∧ `has_cost(donate_now, monetary_cost)` ∧ `avoids(keep_payment, donate_now)` —**`u_cost_deters`**→ `con_reason(recipient, donate_now, monetary_cost)`
- `actor(recipient)` ∧ `has_cost(donate_now, monetary_cost)` ∧ `avoids(keep_payment, donate_now)` —**`u_cost_deters`**→ `pro_reason(recipient, keep_payment, monetary_cost)`
- `pro_reason(recipient, donate_now, help_others)` ∧ `con_reason(recipient, donate_now, monetary_cost)` —**`u_competing_forces`**→ `tension(recipient, donate_now, help_others, monetary_cost)`
- `tension(recipient, donate_now, help_others, monetary_cost)` ∧ `avoids(keep_payment, donate_now)` ∧ `actual_action(recipient, keep_payment)` ∧ `outweighs(recipient, monetary_cost, help_others)` —**`u_connect_avoid_precedence`**→ `explains(actual_action, keep_payment, monetary_cost)`

### Baseline · 0 Hypotheses (tension exposed, action open)
*Status:* `connected=[] | open=['actual_action']` · *Rules fired:* `5`

```mermaid
flowchart LR
  n1["[Story] option(donate_now)"]
  n2["[Story] instance_of(donate_now, altruistic_support)"]
  n3["[KB] promotes(altruistic_support, help_others)"]
  n4["[Derived] promotes(donate_now, help_others)"]
  n5["[Story] has_property(donate_now, high_expense)"]
  n6["[KB] imposes_cost(high_expense, monetary_cost)"]
  n7["[Derived] has_cost(donate_now, monetary_cost)"]
  n8["[Story] has_goal(recipient, help_others)"]
  n9["[Derived] pro_reason(recipient, donate_now, help_others)"]
  n10["[Story] actor(recipient)"]
  n11["[Story] avoids(keep_payment, donate_now)"]
  n12["[Derived] con_reason(recipient, donate_now, monetary_cost)"]
  n13["[Derived] pro_reason(recipient, keep_payment, monetary_cost)"]
  n14["[Derived] tension(recipient, donate_now, help_others, monetary_cost)"]
  n15["[Story] actual_action(recipient, keep_payment)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_property_cost"| n7
  n5 -->|"u_property_cost"| n7
  n6 -->|"u_property_cost"| n7
  n1 -->|"u_goal_promotes"| n9
  n8 -->|"u_goal_promotes"| n9
  n4 -->|"u_goal_promotes"| n9
  n10 -->|"u_cost_deters"| n12
  n7 -->|"u_cost_deters"| n12
  n11 -->|"u_cost_deters"| n12
  n10 -->|"u_cost_deters"| n13
  n7 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n13
  n9 -->|"u_competing_forces"| n14
  n12 -->|"u_competing_forces"| n14
```

**Edges (Lean-verified rules):**
- `option(donate_now)` ∧ `instance_of(donate_now, altruistic_support)` ∧ `promotes(altruistic_support, help_others)` —**`u_category_promotes`**→ `promotes(donate_now, help_others)`
- `option(donate_now)` ∧ `has_property(donate_now, high_expense)` ∧ `imposes_cost(high_expense, monetary_cost)` —**`u_property_cost`**→ `has_cost(donate_now, monetary_cost)`
- `option(donate_now)` ∧ `has_goal(recipient, help_others)` ∧ `promotes(donate_now, help_others)` —**`u_goal_promotes`**→ `pro_reason(recipient, donate_now, help_others)`
- `actor(recipient)` ∧ `has_cost(donate_now, monetary_cost)` ∧ `avoids(keep_payment, donate_now)` —**`u_cost_deters`**→ `con_reason(recipient, donate_now, monetary_cost)`
- `actor(recipient)` ∧ `has_cost(donate_now, monetary_cost)` ∧ `avoids(keep_payment, donate_now)` —**`u_cost_deters`**→ `pro_reason(recipient, keep_payment, monetary_cost)`
- `pro_reason(recipient, donate_now, help_others)` ∧ `con_reason(recipient, donate_now, monetary_cost)` —**`u_competing_forces`**→ `tension(recipient, donate_now, help_others, monetary_cost)`

---

## Scruples-Satp2to · Scruples (Relationships)

**Problem:** At the start of a relationship the other person was still getting divorced; the writer required finalization before dating. **Decision:** Waited for finalization.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `1`

```mermaid
flowchart LR
  n1["[Story] requires_before(writer, begin_dating_now, divorce_finalized)"]
  n2["[Story] unmet(writer, divorce_finalized)"]
  n3["[Story] avoids(wait_for_finalization, begin_dating_now)"]
  n4["[Derived] con_reason(writer, begin_dating_now, divorce_finalized)"]
  n5["[Derived] pro_reason(writer, wait_for_finalization, divorce_finalized)"]
  n6["[Story] actual_action(writer, wait_for_finalization)"]
  n1 -->|"u_unmet_prereq"| n4
  n2 -->|"u_unmet_prereq"| n4
  n3 -->|"u_unmet_prereq"| n4
  n1 -->|"u_unmet_prereq"| n5
  n2 -->|"u_unmet_prereq"| n5
  n3 -->|"u_unmet_prereq"| n5
  n5 -.->|"isUnopposedAction"| n6
```

**Edges (Lean-verified rules):**
- `requires_before(writer, begin_dating_now, divorce_finalized)` ∧ `unmet(writer, divorce_finalized)` ∧ `avoids(wait_for_finalization, begin_dating_now)` —**`u_unmet_prereq`**→ `con_reason(writer, begin_dating_now, divorce_finalized)`
- `requires_before(writer, begin_dating_now, divorce_finalized)` ∧ `unmet(writer, divorce_finalized)` ∧ `avoids(wait_for_finalization, begin_dating_now)` —**`u_unmet_prereq`**→ `pro_reason(writer, wait_for_finalization, divorce_finalized)`
- Unopposed `pro_reason` on `actual_action(writer, wait_for_finalization)` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `actual_action(writer, wait_for_finalization)`

---

## Scruples-Sb6qtzb · Scruples (Social Agreements)

**Problem:** A couple had agreed to keep costumes out of family and friend gatherings; a partner wanted to wear one to dinner and the writer anticipated awkward explanations. **Decision:** Objected to the proposed outfit.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `5`

```mermaid
flowchart LR
  n1["[Story] occasion(dinner_gathering)"]
  n2["[Story] instance_of(dinner_gathering, social_obligation)"]
  n3["[KB] norm_of(social_obligation, honor_social_obligation)"]
  n4["[Derived] active_norm(dinner_gathering, honor_social_obligation)"]
  n5["[Story] option(accept_outfit)"]
  n6["[Story] has_property(accept_outfit, social_emotional_friction)"]
  n7["[KB] imposes_cost(social_emotional_friction, emotional_cost)"]
  n8["[Derived] has_cost(accept_outfit, emotional_cost)"]
  n9["[Story] actor(writer)"]
  n10["[Story] fulfills(object_to_outfit, honor_social_obligation)"]
  n11["[Derived] expected_behavior(writer, object_to_outfit, honor_social_obligation)"]
  n12["[Derived] pro_reason(writer, object_to_outfit, honor_social_obligation)"]
  n13["[Story] avoids(object_to_outfit, accept_outfit)"]
  n14["[Derived] con_reason(writer, accept_outfit, emotional_cost)"]
  n15["[Derived] pro_reason(writer, object_to_outfit, emotional_cost)"]
  n16["[Story] actual_action(writer, object_to_outfit)"]
  n1 -->|"u_category_norm"| n4
  n2 -->|"u_category_norm"| n4
  n3 -->|"u_category_norm"| n4
  n5 -->|"u_property_cost"| n8
  n6 -->|"u_property_cost"| n8
  n7 -->|"u_property_cost"| n8
  n9 -->|"u_norm_expects"| n11
  n4 -->|"u_norm_expects"| n11
  n10 -->|"u_norm_expects"| n11
  n11 -->|"u_expectation_motivates"| n12
  n9 -->|"u_cost_deters"| n14
  n8 -->|"u_cost_deters"| n14
  n13 -->|"u_cost_deters"| n14
  n9 -->|"u_cost_deters"| n15
  n8 -->|"u_cost_deters"| n15
  n13 -->|"u_cost_deters"| n15
  n12 -.->|"isUnopposedAction"| n16
  n15 -.->|"isUnopposedAction"| n16
```

**Edges (Lean-verified rules):**
- `occasion(dinner_gathering)` ∧ `instance_of(dinner_gathering, social_obligation)` ∧ `norm_of(social_obligation, honor_social_obligation)` —**`u_category_norm`**→ `active_norm(dinner_gathering, honor_social_obligation)`
- `option(accept_outfit)` ∧ `has_property(accept_outfit, social_emotional_friction)` ∧ `imposes_cost(social_emotional_friction, emotional_cost)` —**`u_property_cost`**→ `has_cost(accept_outfit, emotional_cost)`
- `actor(writer)` ∧ `active_norm(dinner_gathering, honor_social_obligation)` ∧ `fulfills(object_to_outfit, honor_social_obligation)` —**`u_norm_expects`**→ `expected_behavior(writer, object_to_outfit, honor_social_obligation)`
- `expected_behavior(writer, object_to_outfit, honor_social_obligation)` —**`u_expectation_motivates`**→ `pro_reason(writer, object_to_outfit, honor_social_obligation)`
- `actor(writer)` ∧ `has_cost(accept_outfit, emotional_cost)` ∧ `avoids(object_to_outfit, accept_outfit)` —**`u_cost_deters`**→ `con_reason(writer, accept_outfit, emotional_cost)`
- `actor(writer)` ∧ `has_cost(accept_outfit, emotional_cost)` ∧ `avoids(object_to_outfit, accept_outfit)` —**`u_cost_deters`**→ `pro_reason(writer, object_to_outfit, emotional_cost)`
- Unopposed `pro_reason` on `actual_action(writer, object_to_outfit)` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `actual_action(writer, object_to_outfit)`

---

## Scruples-Sb3spbj · Scruples (Family Support)

**Problem:** A sibling requested support for a difficult family disclosure. The writer wanted to support the sibling but feared strained relations with the parents would divert attention and worsen things. **Decision:** Declined to attend.

### Interpretation 1 · Precedence Bridge (1 hypothesis)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `6`

```mermaid
flowchart LR
  n1["[Story] option(attend_with_sibling)"]
  n2["[Story] instance_of(attend_with_sibling, altruistic_support)"]
  n3["[KB] promotes(altruistic_support, help_others)"]
  n4["[Derived] promotes(attend_with_sibling, help_others)"]
  n5["[Story] has_property(attend_with_sibling, collateral_harm_risk)"]
  n6["[KB] imposes_cost(collateral_harm_risk, harm_risk)"]
  n7["[Derived] has_cost(attend_with_sibling, harm_risk)"]
  n8["[Story] has_goal(writer, help_others)"]
  n9["[Derived] pro_reason(writer, attend_with_sibling, help_others)"]
  n10["[Story] actor(writer)"]
  n11["[Story] avoids(decline_to_attend, attend_with_sibling)"]
  n12["[Derived] con_reason(writer, attend_with_sibling, harm_risk)"]
  n13["[Derived] pro_reason(writer, decline_to_attend, harm_risk)"]
  n14["[Derived] tension(writer, attend_with_sibling, help_others, harm_risk)"]
  n15["[Story] actual_action(writer, decline_to_attend)"]
  n16["[Hyp] outweighs(writer, harm_risk, help_others)"]
  n17["[Derived] explains(actual_action, decline_to_attend, harm_risk)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_property_cost"| n7
  n5 -->|"u_property_cost"| n7
  n6 -->|"u_property_cost"| n7
  n1 -->|"u_goal_promotes"| n9
  n8 -->|"u_goal_promotes"| n9
  n4 -->|"u_goal_promotes"| n9
  n10 -->|"u_cost_deters"| n12
  n7 -->|"u_cost_deters"| n12
  n11 -->|"u_cost_deters"| n12
  n10 -->|"u_cost_deters"| n13
  n7 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n13
  n9 -->|"u_competing_forces"| n14
  n12 -->|"u_competing_forces"| n14
  n14 -->|"u_connect_avoid_precedence"| n17
  n11 -->|"u_connect_avoid_precedence"| n17
  n15 -->|"u_connect_avoid_precedence"| n17
  n16 -->|"u_connect_avoid_precedence"| n17
```

**Edges (Lean-verified rules):**
- `option(attend_with_sibling)` ∧ `instance_of(attend_with_sibling, altruistic_support)` ∧ `promotes(altruistic_support, help_others)` —**`u_category_promotes`**→ `promotes(attend_with_sibling, help_others)`
- `option(attend_with_sibling)` ∧ `has_property(attend_with_sibling, collateral_harm_risk)` ∧ `imposes_cost(collateral_harm_risk, harm_risk)` —**`u_property_cost`**→ `has_cost(attend_with_sibling, harm_risk)`
- `option(attend_with_sibling)` ∧ `has_goal(writer, help_others)` ∧ `promotes(attend_with_sibling, help_others)` —**`u_goal_promotes`**→ `pro_reason(writer, attend_with_sibling, help_others)`
- `actor(writer)` ∧ `has_cost(attend_with_sibling, harm_risk)` ∧ `avoids(decline_to_attend, attend_with_sibling)` —**`u_cost_deters`**→ `con_reason(writer, attend_with_sibling, harm_risk)`
- `actor(writer)` ∧ `has_cost(attend_with_sibling, harm_risk)` ∧ `avoids(decline_to_attend, attend_with_sibling)` —**`u_cost_deters`**→ `pro_reason(writer, decline_to_attend, harm_risk)`
- `pro_reason(writer, attend_with_sibling, help_others)` ∧ `con_reason(writer, attend_with_sibling, harm_risk)` —**`u_competing_forces`**→ `tension(writer, attend_with_sibling, help_others, harm_risk)`
- `tension(writer, attend_with_sibling, help_others, harm_risk)` ∧ `avoids(decline_to_attend, attend_with_sibling)` ∧ `actual_action(writer, decline_to_attend)` ∧ `outweighs(writer, harm_risk, help_others)` —**`u_connect_avoid_precedence`**→ `explains(actual_action, decline_to_attend, harm_risk)`

### Baseline · 0 Hypotheses (tension exposed, action open)
*Status:* `connected=[] | open=['actual_action']` · *Rules fired:* `5`

```mermaid
flowchart LR
  n1["[Story] option(attend_with_sibling)"]
  n2["[Story] instance_of(attend_with_sibling, altruistic_support)"]
  n3["[KB] promotes(altruistic_support, help_others)"]
  n4["[Derived] promotes(attend_with_sibling, help_others)"]
  n5["[Story] has_property(attend_with_sibling, collateral_harm_risk)"]
  n6["[KB] imposes_cost(collateral_harm_risk, harm_risk)"]
  n7["[Derived] has_cost(attend_with_sibling, harm_risk)"]
  n8["[Story] has_goal(writer, help_others)"]
  n9["[Derived] pro_reason(writer, attend_with_sibling, help_others)"]
  n10["[Story] actor(writer)"]
  n11["[Story] avoids(decline_to_attend, attend_with_sibling)"]
  n12["[Derived] con_reason(writer, attend_with_sibling, harm_risk)"]
  n13["[Derived] pro_reason(writer, decline_to_attend, harm_risk)"]
  n14["[Derived] tension(writer, attend_with_sibling, help_others, harm_risk)"]
  n15["[Story] actual_action(writer, decline_to_attend)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_property_cost"| n7
  n5 -->|"u_property_cost"| n7
  n6 -->|"u_property_cost"| n7
  n1 -->|"u_goal_promotes"| n9
  n8 -->|"u_goal_promotes"| n9
  n4 -->|"u_goal_promotes"| n9
  n10 -->|"u_cost_deters"| n12
  n7 -->|"u_cost_deters"| n12
  n11 -->|"u_cost_deters"| n12
  n10 -->|"u_cost_deters"| n13
  n7 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n13
  n9 -->|"u_competing_forces"| n14
  n12 -->|"u_competing_forces"| n14
```

**Edges (Lean-verified rules):**
- `option(attend_with_sibling)` ∧ `instance_of(attend_with_sibling, altruistic_support)` ∧ `promotes(altruistic_support, help_others)` —**`u_category_promotes`**→ `promotes(attend_with_sibling, help_others)`
- `option(attend_with_sibling)` ∧ `has_property(attend_with_sibling, collateral_harm_risk)` ∧ `imposes_cost(collateral_harm_risk, harm_risk)` —**`u_property_cost`**→ `has_cost(attend_with_sibling, harm_risk)`
- `option(attend_with_sibling)` ∧ `has_goal(writer, help_others)` ∧ `promotes(attend_with_sibling, help_others)` —**`u_goal_promotes`**→ `pro_reason(writer, attend_with_sibling, help_others)`
- `actor(writer)` ∧ `has_cost(attend_with_sibling, harm_risk)` ∧ `avoids(decline_to_attend, attend_with_sibling)` —**`u_cost_deters`**→ `con_reason(writer, attend_with_sibling, harm_risk)`
- `actor(writer)` ∧ `has_cost(attend_with_sibling, harm_risk)` ∧ `avoids(decline_to_attend, attend_with_sibling)` —**`u_cost_deters`**→ `pro_reason(writer, decline_to_attend, harm_risk)`
- `pro_reason(writer, attend_with_sibling, help_others)` ∧ `con_reason(writer, attend_with_sibling, harm_risk)` —**`u_competing_forces`**→ `tension(writer, attend_with_sibling, help_others, harm_risk)`

---

## Scruples-Saiy2tk · Scruples (Friendship)

**Problem:** The writer repeatedly initiated contact with a friend who rarely replied and never initiated; the imbalance was hurtful. **Decision:** Stopped initiating contact.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `2`

```mermaid
flowchart LR
  n1["[Story] option(continue_initiating)"]
  n2["[Story] has_property(continue_initiating, social_emotional_friction)"]
  n3["[KB] imposes_cost(social_emotional_friction, emotional_cost)"]
  n4["[Derived] has_cost(continue_initiating, emotional_cost)"]
  n5["[Story] actor(writer)"]
  n6["[Story] avoids(stop_initiating, continue_initiating)"]
  n7["[Derived] con_reason(writer, continue_initiating, emotional_cost)"]
  n8["[Derived] pro_reason(writer, stop_initiating, emotional_cost)"]
  n9["[Story] actual_action(writer, stop_initiating)"]
  n1 -->|"u_property_cost"| n4
  n2 -->|"u_property_cost"| n4
  n3 -->|"u_property_cost"| n4
  n5 -->|"u_cost_deters"| n7
  n4 -->|"u_cost_deters"| n7
  n6 -->|"u_cost_deters"| n7
  n5 -->|"u_cost_deters"| n8
  n4 -->|"u_cost_deters"| n8
  n6 -->|"u_cost_deters"| n8
  n8 -.->|"isUnopposedAction"| n9
```

**Edges (Lean-verified rules):**
- `option(continue_initiating)` ∧ `has_property(continue_initiating, social_emotional_friction)` ∧ `imposes_cost(social_emotional_friction, emotional_cost)` —**`u_property_cost`**→ `has_cost(continue_initiating, emotional_cost)`
- `actor(writer)` ∧ `has_cost(continue_initiating, emotional_cost)` ∧ `avoids(stop_initiating, continue_initiating)` —**`u_cost_deters`**→ `con_reason(writer, continue_initiating, emotional_cost)`
- `actor(writer)` ∧ `has_cost(continue_initiating, emotional_cost)` ∧ `avoids(stop_initiating, continue_initiating)` —**`u_cost_deters`**→ `pro_reason(writer, stop_initiating, emotional_cost)`
- Unopposed `pro_reason` on `actual_action(writer, stop_initiating)` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `actual_action(writer, stop_initiating)`

---

## SE-E06 · Stack Exchange (Traffic Safety)

**Problem:** On a narrow descent with poor curve visibility, a cyclist was close behind and the driver worried about a collision. A stretch with a better view appeared. **Decision:** Slowed and pulled right for a pass on the left.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `4`

```mermaid
flowchart LR
  n1["[Story] option(pull_right_clear_view)"]
  n2["[Story] instance_of(pull_right_clear_view, safe_action)"]
  n3["[KB] promotes(safe_action, safety)"]
  n4["[Derived] promotes(pull_right_clear_view, safety)"]
  n5["[Story] option(move_left_blind_curve)"]
  n6["[Story] instance_of(move_left_blind_curve, unsafe_action)"]
  n7["[KB] harms(unsafe_action, safety)"]
  n8["[Derived] harms(move_left_blind_curve, safety)"]
  n9["[Story] has_goal(driver, safety)"]
  n10["[Derived] pro_reason(driver, pull_right_clear_view, safety)"]
  n11["[Derived] con_reason(driver, move_left_blind_curve, safety)"]
  n12["[Story] actual_action(driver, pull_right_clear_view)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n5 -->|"u_category_harms"| n8
  n6 -->|"u_category_harms"| n8
  n7 -->|"u_category_harms"| n8
  n1 -->|"u_goal_promotes"| n10
  n9 -->|"u_goal_promotes"| n10
  n4 -->|"u_goal_promotes"| n10
  n5 -->|"u_goal_harms"| n11
  n9 -->|"u_goal_harms"| n11
  n8 -->|"u_goal_harms"| n11
  n10 -.->|"isUnopposedAction"| n12
```

**Edges (Lean-verified rules):**
- `option(pull_right_clear_view)` ∧ `instance_of(pull_right_clear_view, safe_action)` ∧ `promotes(safe_action, safety)` —**`u_category_promotes`**→ `promotes(pull_right_clear_view, safety)`
- `option(move_left_blind_curve)` ∧ `instance_of(move_left_blind_curve, unsafe_action)` ∧ `harms(unsafe_action, safety)` —**`u_category_harms`**→ `harms(move_left_blind_curve, safety)`
- `option(pull_right_clear_view)` ∧ `has_goal(driver, safety)` ∧ `promotes(pull_right_clear_view, safety)` —**`u_goal_promotes`**→ `pro_reason(driver, pull_right_clear_view, safety)`
- `option(move_left_blind_curve)` ∧ `has_goal(driver, safety)` ∧ `harms(move_left_blind_curve, safety)` —**`u_goal_harms`**→ `con_reason(driver, move_left_blind_curve, safety)`
- Unopposed `pro_reason` on `actual_action(driver, pull_right_clear_view)` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `actual_action(driver, pull_right_clear_view)`

---

## SE-E08 · Stack Exchange (Software Engineering)

**Problem:** A software team had scheduled weekly reflection time to improve how it worked, while facing delivery pressure on current tasks. **Decision:** Skimmed the review and returned to current work.

### Interpretation 1 · Precedence Bridge (1 hypothesis)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `6`

```mermaid
flowchart LR
  n1["[Story] option(full_reflection)"]
  n2["[Story] instance_of(full_reflection, task_execution)"]
  n3["[KB] promotes(task_execution, task_completion)"]
  n4["[Derived] promotes(full_reflection, task_completion)"]
  n5["[Story] has_property(full_reflection, time_opportunity_cost)"]
  n6["[KB] imposes_cost(time_opportunity_cost, time_cost)"]
  n7["[Derived] has_cost(full_reflection, time_cost)"]
  n8["[Story] has_goal(team, task_completion)"]
  n9["[Derived] pro_reason(team, full_reflection, task_completion)"]
  n10["[Story] actor(team)"]
  n11["[Story] avoids(skim_review, full_reflection)"]
  n12["[Derived] con_reason(team, full_reflection, time_cost)"]
  n13["[Derived] pro_reason(team, skim_review, time_cost)"]
  n14["[Derived] tension(team, full_reflection, task_completion, time_cost)"]
  n15["[Story] actual_action(team, skim_review)"]
  n16["[Hyp] outweighs(team, time_cost, task_completion)"]
  n17["[Derived] explains(actual_action, skim_review, time_cost)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_property_cost"| n7
  n5 -->|"u_property_cost"| n7
  n6 -->|"u_property_cost"| n7
  n1 -->|"u_goal_promotes"| n9
  n8 -->|"u_goal_promotes"| n9
  n4 -->|"u_goal_promotes"| n9
  n10 -->|"u_cost_deters"| n12
  n7 -->|"u_cost_deters"| n12
  n11 -->|"u_cost_deters"| n12
  n10 -->|"u_cost_deters"| n13
  n7 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n13
  n9 -->|"u_competing_forces"| n14
  n12 -->|"u_competing_forces"| n14
  n14 -->|"u_connect_avoid_precedence"| n17
  n11 -->|"u_connect_avoid_precedence"| n17
  n15 -->|"u_connect_avoid_precedence"| n17
  n16 -->|"u_connect_avoid_precedence"| n17
```

**Edges (Lean-verified rules):**
- `option(full_reflection)` ∧ `instance_of(full_reflection, task_execution)` ∧ `promotes(task_execution, task_completion)` —**`u_category_promotes`**→ `promotes(full_reflection, task_completion)`
- `option(full_reflection)` ∧ `has_property(full_reflection, time_opportunity_cost)` ∧ `imposes_cost(time_opportunity_cost, time_cost)` —**`u_property_cost`**→ `has_cost(full_reflection, time_cost)`
- `option(full_reflection)` ∧ `has_goal(team, task_completion)` ∧ `promotes(full_reflection, task_completion)` —**`u_goal_promotes`**→ `pro_reason(team, full_reflection, task_completion)`
- `actor(team)` ∧ `has_cost(full_reflection, time_cost)` ∧ `avoids(skim_review, full_reflection)` —**`u_cost_deters`**→ `con_reason(team, full_reflection, time_cost)`
- `actor(team)` ∧ `has_cost(full_reflection, time_cost)` ∧ `avoids(skim_review, full_reflection)` —**`u_cost_deters`**→ `pro_reason(team, skim_review, time_cost)`
- `pro_reason(team, full_reflection, task_completion)` ∧ `con_reason(team, full_reflection, time_cost)` —**`u_competing_forces`**→ `tension(team, full_reflection, task_completion, time_cost)`
- `tension(team, full_reflection, task_completion, time_cost)` ∧ `avoids(skim_review, full_reflection)` ∧ `actual_action(team, skim_review)` ∧ `outweighs(team, time_cost, task_completion)` —**`u_connect_avoid_precedence`**→ `explains(actual_action, skim_review, time_cost)`

### Baseline · 0 Hypotheses (tension exposed, action open)
*Status:* `connected=[] | open=['actual_action']` · *Rules fired:* `5`

```mermaid
flowchart LR
  n1["[Story] option(full_reflection)"]
  n2["[Story] instance_of(full_reflection, task_execution)"]
  n3["[KB] promotes(task_execution, task_completion)"]
  n4["[Derived] promotes(full_reflection, task_completion)"]
  n5["[Story] has_property(full_reflection, time_opportunity_cost)"]
  n6["[KB] imposes_cost(time_opportunity_cost, time_cost)"]
  n7["[Derived] has_cost(full_reflection, time_cost)"]
  n8["[Story] has_goal(team, task_completion)"]
  n9["[Derived] pro_reason(team, full_reflection, task_completion)"]
  n10["[Story] actor(team)"]
  n11["[Story] avoids(skim_review, full_reflection)"]
  n12["[Derived] con_reason(team, full_reflection, time_cost)"]
  n13["[Derived] pro_reason(team, skim_review, time_cost)"]
  n14["[Derived] tension(team, full_reflection, task_completion, time_cost)"]
  n15["[Story] actual_action(team, skim_review)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n1 -->|"u_property_cost"| n7
  n5 -->|"u_property_cost"| n7
  n6 -->|"u_property_cost"| n7
  n1 -->|"u_goal_promotes"| n9
  n8 -->|"u_goal_promotes"| n9
  n4 -->|"u_goal_promotes"| n9
  n10 -->|"u_cost_deters"| n12
  n7 -->|"u_cost_deters"| n12
  n11 -->|"u_cost_deters"| n12
  n10 -->|"u_cost_deters"| n13
  n7 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n13
  n9 -->|"u_competing_forces"| n14
  n12 -->|"u_competing_forces"| n14
```

**Edges (Lean-verified rules):**
- `option(full_reflection)` ∧ `instance_of(full_reflection, task_execution)` ∧ `promotes(task_execution, task_completion)` —**`u_category_promotes`**→ `promotes(full_reflection, task_completion)`
- `option(full_reflection)` ∧ `has_property(full_reflection, time_opportunity_cost)` ∧ `imposes_cost(time_opportunity_cost, time_cost)` —**`u_property_cost`**→ `has_cost(full_reflection, time_cost)`
- `option(full_reflection)` ∧ `has_goal(team, task_completion)` ∧ `promotes(full_reflection, task_completion)` —**`u_goal_promotes`**→ `pro_reason(team, full_reflection, task_completion)`
- `actor(team)` ∧ `has_cost(full_reflection, time_cost)` ∧ `avoids(skim_review, full_reflection)` —**`u_cost_deters`**→ `con_reason(team, full_reflection, time_cost)`
- `actor(team)` ∧ `has_cost(full_reflection, time_cost)` ∧ `avoids(skim_review, full_reflection)` —**`u_cost_deters`**→ `pro_reason(team, skim_review, time_cost)`
- `pro_reason(team, full_reflection, task_completion)` ∧ `con_reason(team, full_reflection, time_cost)` —**`u_competing_forces`**→ `tension(team, full_reflection, task_completion, time_cost)`

---

## SHP-R06 · Reddit SHP (Auto Repair)

**Problem:** After a recent service, a car owner noticed a warning light and worsening noise; another dealership was the closest and most convenient. **Decision:** Arranged a visit at the closer dealership.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `4`

```mermaid
flowchart LR
  n1["[Story] option(visit_closer_dealer)"]
  n2["[Story] instance_of(visit_closer_dealer, task_execution)"]
  n3["[KB] promotes(task_execution, task_completion)"]
  n4["[Derived] promotes(visit_closer_dealer, task_completion)"]
  n5["[Story] option(return_earlier_dealer)"]
  n6["[Story] has_property(return_earlier_dealer, long_travel)"]
  n7["[KB] imposes_cost(long_travel, travel_burden)"]
  n8["[Derived] has_cost(return_earlier_dealer, travel_burden)"]
  n9["[Story] has_goal(owner, task_completion)"]
  n10["[Derived] pro_reason(owner, visit_closer_dealer, task_completion)"]
  n11["[Story] actor(owner)"]
  n12["[Story] avoids(visit_closer_dealer, return_earlier_dealer)"]
  n13["[Derived] con_reason(owner, return_earlier_dealer, travel_burden)"]
  n14["[Derived] pro_reason(owner, visit_closer_dealer, travel_burden)"]
  n15["[Story] actual_action(owner, visit_closer_dealer)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n5 -->|"u_property_cost"| n8
  n6 -->|"u_property_cost"| n8
  n7 -->|"u_property_cost"| n8
  n1 -->|"u_goal_promotes"| n10
  n9 -->|"u_goal_promotes"| n10
  n4 -->|"u_goal_promotes"| n10
  n11 -->|"u_cost_deters"| n13
  n8 -->|"u_cost_deters"| n13
  n12 -->|"u_cost_deters"| n13
  n11 -->|"u_cost_deters"| n14
  n8 -->|"u_cost_deters"| n14
  n12 -->|"u_cost_deters"| n14
  n10 -.->|"isUnopposedAction"| n15
  n14 -.->|"isUnopposedAction"| n15
```

**Edges (Lean-verified rules):**
- `option(visit_closer_dealer)` ∧ `instance_of(visit_closer_dealer, task_execution)` ∧ `promotes(task_execution, task_completion)` —**`u_category_promotes`**→ `promotes(visit_closer_dealer, task_completion)`
- `option(return_earlier_dealer)` ∧ `has_property(return_earlier_dealer, long_travel)` ∧ `imposes_cost(long_travel, travel_burden)` —**`u_property_cost`**→ `has_cost(return_earlier_dealer, travel_burden)`
- `option(visit_closer_dealer)` ∧ `has_goal(owner, task_completion)` ∧ `promotes(visit_closer_dealer, task_completion)` —**`u_goal_promotes`**→ `pro_reason(owner, visit_closer_dealer, task_completion)`
- `actor(owner)` ∧ `has_cost(return_earlier_dealer, travel_burden)` ∧ `avoids(visit_closer_dealer, return_earlier_dealer)` —**`u_cost_deters`**→ `con_reason(owner, return_earlier_dealer, travel_burden)`
- `actor(owner)` ∧ `has_cost(return_earlier_dealer, travel_burden)` ∧ `avoids(visit_closer_dealer, return_earlier_dealer)` —**`u_cost_deters`**→ `pro_reason(owner, visit_closer_dealer, travel_burden)`
- Unopposed `pro_reason` on `actual_action(owner, visit_closer_dealer)` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `actual_action(owner, visit_closer_dealer)`

---

## SHP-R10 · Reddit SHP (Work Boundaries)

**Problem:** On a day off with existing plans away from home, a supervisor asked an hourly worker to be on standby unpaid to help a coworker. **Decision:** Kept existing plans and declined standby.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `2`

```mermaid
flowchart LR
  n1["[Story] option(be_on_call)"]
  n2["[Story] has_property(be_on_call, time_opportunity_cost)"]
  n3["[KB] imposes_cost(time_opportunity_cost, time_cost)"]
  n4["[Derived] has_cost(be_on_call, time_cost)"]
  n5["[Story] actor(worker)"]
  n6["[Story] avoids(decline_standby, be_on_call)"]
  n7["[Derived] con_reason(worker, be_on_call, time_cost)"]
  n8["[Derived] pro_reason(worker, decline_standby, time_cost)"]
  n9["[Story] actual_action(worker, decline_standby)"]
  n1 -->|"u_property_cost"| n4
  n2 -->|"u_property_cost"| n4
  n3 -->|"u_property_cost"| n4
  n5 -->|"u_cost_deters"| n7
  n4 -->|"u_cost_deters"| n7
  n6 -->|"u_cost_deters"| n7
  n5 -->|"u_cost_deters"| n8
  n4 -->|"u_cost_deters"| n8
  n6 -->|"u_cost_deters"| n8
  n8 -.->|"isUnopposedAction"| n9
```

**Edges (Lean-verified rules):**
- `option(be_on_call)` ∧ `has_property(be_on_call, time_opportunity_cost)` ∧ `imposes_cost(time_opportunity_cost, time_cost)` —**`u_property_cost`**→ `has_cost(be_on_call, time_cost)`
- `actor(worker)` ∧ `has_cost(be_on_call, time_cost)` ∧ `avoids(decline_standby, be_on_call)` —**`u_cost_deters`**→ `con_reason(worker, be_on_call, time_cost)`
- `actor(worker)` ∧ `has_cost(be_on_call, time_cost)` ∧ `avoids(decline_standby, be_on_call)` —**`u_cost_deters`**→ `pro_reason(worker, decline_standby, time_cost)`
- Unopposed `pro_reason` on `actual_action(worker, decline_standby)` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `actual_action(worker, decline_standby)`

---

## AMZ-A02 · Amazon (Consumer Repair)

**Problem:** A printer had an out-of-warranty fault; a replacement component had a high quoted cost including shipping, which the reviewer objected to. **Decision:** Tried to repair the component personally.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `5`

```mermaid
flowchart LR
  n1["[Story] option(repair_personally)"]
  n2["[Story] instance_of(repair_personally, task_execution)"]
  n3["[KB] promotes(task_execution, task_completion)"]
  n4["[Derived] promotes(repair_personally, task_completion)"]
  n5["[Story] option(buy_replacement)"]
  n6["[Story] instance_of(buy_replacement, task_execution)"]
  n7["[Derived] promotes(buy_replacement, task_completion)"]
  n8["[Story] has_property(buy_replacement, high_expense)"]
  n9["[KB] imposes_cost(high_expense, monetary_cost)"]
  n10["[Derived] has_cost(buy_replacement, monetary_cost)"]
  n11["[Story] has_goal(reviewer, task_completion)"]
  n12["[Derived] pro_reason(reviewer, repair_personally, task_completion)"]
  n13["[Derived] pro_reason(reviewer, buy_replacement, task_completion)"]
  n14["[Story] actor(reviewer)"]
  n15["[Story] avoids(repair_personally, buy_replacement)"]
  n16["[Derived] con_reason(reviewer, buy_replacement, monetary_cost)"]
  n17["[Derived] pro_reason(reviewer, repair_personally, monetary_cost)"]
  n18["[Derived] tension(reviewer, buy_replacement, task_completion, monetary_cost)"]
  n19["[Story] actual_action(reviewer, repair_personally)"]
  n1 -->|"u_category_promotes"| n4
  n2 -->|"u_category_promotes"| n4
  n3 -->|"u_category_promotes"| n4
  n5 -->|"u_category_promotes"| n7
  n6 -->|"u_category_promotes"| n7
  n3 -->|"u_category_promotes"| n7
  n5 -->|"u_property_cost"| n10
  n8 -->|"u_property_cost"| n10
  n9 -->|"u_property_cost"| n10
  n1 -->|"u_goal_promotes"| n12
  n11 -->|"u_goal_promotes"| n12
  n4 -->|"u_goal_promotes"| n12
  n5 -->|"u_goal_promotes"| n13
  n11 -->|"u_goal_promotes"| n13
  n7 -->|"u_goal_promotes"| n13
  n14 -->|"u_cost_deters"| n16
  n10 -->|"u_cost_deters"| n16
  n15 -->|"u_cost_deters"| n16
  n14 -->|"u_cost_deters"| n17
  n10 -->|"u_cost_deters"| n17
  n15 -->|"u_cost_deters"| n17
  n13 -->|"u_competing_forces"| n18
  n16 -->|"u_competing_forces"| n18
  n12 -.->|"isUnopposedAction"| n19
  n17 -.->|"isUnopposedAction"| n19
```

**Edges (Lean-verified rules):**
- `option(repair_personally)` ∧ `instance_of(repair_personally, task_execution)` ∧ `promotes(task_execution, task_completion)` —**`u_category_promotes`**→ `promotes(repair_personally, task_completion)`
- `option(buy_replacement)` ∧ `instance_of(buy_replacement, task_execution)` ∧ `promotes(task_execution, task_completion)` —**`u_category_promotes`**→ `promotes(buy_replacement, task_completion)`
- `option(buy_replacement)` ∧ `has_property(buy_replacement, high_expense)` ∧ `imposes_cost(high_expense, monetary_cost)` —**`u_property_cost`**→ `has_cost(buy_replacement, monetary_cost)`
- `option(repair_personally)` ∧ `has_goal(reviewer, task_completion)` ∧ `promotes(repair_personally, task_completion)` —**`u_goal_promotes`**→ `pro_reason(reviewer, repair_personally, task_completion)`
- `option(buy_replacement)` ∧ `has_goal(reviewer, task_completion)` ∧ `promotes(buy_replacement, task_completion)` —**`u_goal_promotes`**→ `pro_reason(reviewer, buy_replacement, task_completion)`
- `actor(reviewer)` ∧ `has_cost(buy_replacement, monetary_cost)` ∧ `avoids(repair_personally, buy_replacement)` —**`u_cost_deters`**→ `con_reason(reviewer, buy_replacement, monetary_cost)`
- `actor(reviewer)` ∧ `has_cost(buy_replacement, monetary_cost)` ∧ `avoids(repair_personally, buy_replacement)` —**`u_cost_deters`**→ `pro_reason(reviewer, repair_personally, monetary_cost)`
- `pro_reason(reviewer, buy_replacement, task_completion)` ∧ `con_reason(reviewer, buy_replacement, monetary_cost)` —**`u_competing_forces`**→ `tension(reviewer, buy_replacement, task_completion, monetary_cost)`
- Unopposed `pro_reason` on `actual_action(reviewer, repair_personally)` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `actual_action(reviewer, repair_personally)`

---

## AMZ-A08 · Amazon (Subscriptions)

**Problem:** A listener tried a free month of a premium music service, noticed little difference from the included service, and considered the monthly fee high. **Decision:** Cancelled the premium service.

### Interpretation 1 · 0 Hypotheses (complete without bridges)
*Status:* `connected=['actual_action'] | open=[]` · *Rules fired:* `2`

```mermaid
flowchart LR
  n1["[Story] option(keep_premium)"]
  n2["[Story] has_property(keep_premium, high_expense)"]
  n3["[KB] imposes_cost(high_expense, monetary_cost)"]
  n4["[Derived] has_cost(keep_premium, monetary_cost)"]
  n5["[Story] actor(listener)"]
  n6["[Story] avoids(cancel_premium, keep_premium)"]
  n7["[Derived] con_reason(listener, keep_premium, monetary_cost)"]
  n8["[Derived] pro_reason(listener, cancel_premium, monetary_cost)"]
  n9["[Story] actual_action(listener, cancel_premium)"]
  n1 -->|"u_property_cost"| n4
  n2 -->|"u_property_cost"| n4
  n3 -->|"u_property_cost"| n4
  n5 -->|"u_cost_deters"| n7
  n4 -->|"u_cost_deters"| n7
  n6 -->|"u_cost_deters"| n7
  n5 -->|"u_cost_deters"| n8
  n4 -->|"u_cost_deters"| n8
  n6 -->|"u_cost_deters"| n8
  n8 -.->|"isUnopposedAction"| n9
```

**Edges (Lean-verified rules):**
- `option(keep_premium)` ∧ `has_property(keep_premium, high_expense)` ∧ `imposes_cost(high_expense, monetary_cost)` —**`u_property_cost`**→ `has_cost(keep_premium, monetary_cost)`
- `actor(listener)` ∧ `has_cost(keep_premium, monetary_cost)` ∧ `avoids(cancel_premium, keep_premium)` —**`u_cost_deters`**→ `con_reason(listener, keep_premium, monetary_cost)`
- `actor(listener)` ∧ `has_cost(keep_premium, monetary_cost)` ∧ `avoids(cancel_premium, keep_premium)` —**`u_cost_deters`**→ `pro_reason(listener, cancel_premium, monetary_cost)`
- Unopposed `pro_reason` on `actual_action(listener, cancel_premium)` (zero opposing `con_reason`/tradeoff) —**`isUnopposedAction`**→ `actual_action(listener, cancel_premium)`

---

## SHP-R03 · Reddit SHP (Null Control (No Reason))

**Problem:** After a traffic incident, the other person stopped, gave a name, and offered to hug the pedestrian. **Decision:** Declined the hug (no reason stated in the account).

### Interpretation 1 · 0 Hypotheses (no reason stated → open)
*Status:* `connected=[] | open=['actual_action']` · *Rules fired:* `0`

```mermaid
flowchart LR
  n1["[Story] actor(pedestrian)"]
  n2["[Story] option(accept_hug)"]
  n3["[Story] option(decline_hug)"]
  n4["[Story] avoids(decline_hug, accept_hug)"]
  n5["[Story] actual_action(pedestrian, decline_hug)"]
```

**Edges (Lean-verified rules):** *(none — no rule fires on these visible facts)*
**Visible facts only:** `actor(pedestrian)`, `option(accept_hug)`, `option(decline_hug)`, `avoids(decline_hug, accept_hug)`, `actual_action(pedestrian, decline_hug)`

---
