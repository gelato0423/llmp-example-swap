(define (problem scene_98)
    (:domain alfworld)

    ; Begin objects
    (:objects
        agent1 - agent
        loc_0 loc_1 loc_2 loc_3 loc_4 loc_5 loc_6 loc_7 loc_8 loc_9
        loc_10 loc_11 loc_12 loc_13 loc_14 loc_15 loc_16 loc_17 loc_18
        loc_19 loc_20 loc_21 loc_22 - location

        cabinet_1 cabinet_2 cabinet_3 cabinet_4 cabinet_5 cabinet_6
        coffeemachine_1 countertop_1 countertop_2 countertop_3
        drawer_1 drawer_2 drawer_3 fridge_1 garbagecan_1 microwave_1
        shelf_1 shelf_2 shelf_3 sinkbasin_1
        stoveburner_1 stoveburner_2 stoveburner_3 stoveburner_4 toaster_1
        - receptacle

        apple_1 apple_2 apple_3 apple_4 - item
        cabinettype coffeemachinetype countertoptype drawertype
        garbagecantype shelftype stoveburnertype toastertype - rtype
        appletype - otype
    )
    ; End objects

    ; Begin init
    (:init
        ; Positions
        (agent_at agent1 loc_0)
        (receptacle_at cabinet_1 loc_1)
        (receptacle_at cabinet_2 loc_2)
        (receptacle_at cabinet_3 loc_3)
        (receptacle_at cabinet_4 loc_4)
        (receptacle_at cabinet_5 loc_5)
        (receptacle_at cabinet_6 loc_6)
        (receptacle_at coffeemachine_1 loc_7)
        (receptacle_at countertop_1 loc_7)
        (receptacle_at countertop_2 loc_8)
        (receptacle_at countertop_3 loc_9)
        (receptacle_at drawer_1 loc_10)
        (receptacle_at drawer_2 loc_11)
        (receptacle_at drawer_3 loc_12)
        (receptacle_at fridge_1 loc_13)
        (receptacle_at garbagecan_1 loc_14)
        (receptacle_at microwave_1 loc_15)
        (receptacle_at shelf_1 loc_16)
        (receptacle_at shelf_2 loc_17)
        (receptacle_at shelf_3 loc_18)
        (receptacle_at sinkbasin_1 loc_19)
        (receptacle_at stoveburner_1 loc_20)
        (receptacle_at stoveburner_2 loc_21)
        (receptacle_at stoveburner_3 loc_20)
        (receptacle_at stoveburner_4 loc_21)
        (receptacle_at toaster_1 loc_22)

        (item_in_receptacle apple_1 countertop_1)
        (item_in_receptacle apple_2 garbagecan_1)
        (item_in_receptacle apple_3 garbagecan_1)
        (item_in_receptacle apple_4 countertop_3)

        ; Types
        (receptacle_type cabinet_1 cabinettype)
        (receptacle_type cabinet_2 cabinettype)
        (receptacle_type cabinet_3 cabinettype)
        (receptacle_type cabinet_4 cabinettype)
        (receptacle_type cabinet_5 cabinettype)
        (receptacle_type cabinet_6 cabinettype)
        (receptacle_type coffeemachine_1 coffeemachinetype)
        (receptacle_type countertop_1 countertoptype)
        (receptacle_type countertop_2 countertoptype)
        (receptacle_type countertop_3 countertoptype)
        (receptacle_type drawer_1 drawertype)
        (receptacle_type drawer_2 drawertype)
        (receptacle_type drawer_3 drawertype)
        (receptacle_type fridge_1 fridgetype)
        (receptacle_type garbagecan_1 garbagecantype)
        (receptacle_type microwave_1 microwavetype)
        (receptacle_type shelf_1 shelftype)
        (receptacle_type shelf_2 shelftype)
        (receptacle_type shelf_3 shelftype)
        (receptacle_type sinkbasin_1 sinkbasintype)
        (receptacle_type stoveburner_1 stoveburnertype)
        (receptacle_type stoveburner_2 stoveburnertype)
        (receptacle_type stoveburner_3 stoveburnertype)
        (receptacle_type stoveburner_4 stoveburnertype)
        (receptacle_type toaster_1 toastertype)

        (item_type apple_1 appletype)
        (item_type apple_2 appletype)
        (item_type apple_3 appletype)
        (item_type apple_4 appletype)

        ; Containment compatibility
        (can_contain countertoptype appletype)
        (can_contain fridgetype appletype)
        (can_contain garbagecantype appletype)
        (can_contain microwavetype appletype)
        (can_contain sinkbasintype appletype)

        ; Attributes
        (receptacle_openable cabinet_2)
        (receptacle_openable cabinet_5)
        (receptacle_openable cabinet_6)
        (receptacle_openable drawer_1)
        (receptacle_openable drawer_2)
        (receptacle_openable drawer_3)
        (receptacle_openable fridge_1)
        (receptacle_openable microwave_1)

        (item_pickupable apple_1)
        (item_cleanable apple_1)
        (item_heatable apple_1)
        (item_coolable apple_1)

        (item_pickupable apple_2)
        (item_cleanable apple_2)
        (item_heatable apple_2)
        (item_coolable apple_2)

        (item_pickupable apple_3)
        (item_cleanable apple_3)
        (item_heatable apple_3)
        (item_coolable apple_3)

        (item_pickupable apple_4)
        (item_cleanable apple_4)
        (item_heatable apple_4)
        (item_coolable apple_4)
    )
    ; End init

    ; Begin goal
    (:goal
        (or
            (and
                (item_hot apple_1)
                (item_in_receptacle apple_1 garbagecan_1)
            )
            (and
                (item_hot apple_2)
                (item_in_receptacle apple_2 garbagecan_1)
            )
            (and
                (item_hot apple_3)
                (item_in_receptacle apple_3 garbagecan_1)
            )
            (and
                (item_hot apple_4)
                (item_in_receptacle apple_4 garbagecan_1)
            )
        )
    )
    ; End goal
)
