(define (problem scene_107)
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
        stoveburner_1 stoveburner_2 stoveburner_3 stoveburner_4
        toaster_1 - receptacle
        mug_1 mug_2 mug_3 - item
        cabinettype coffeemachinetype countertoptype drawertype
        garbagecantype shelftype stoveburnertype toastertype - rtype
        mugtype - otype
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

        (item_in_receptacle mug_1 cabinet_2)
        (item_in_receptacle mug_2 cabinet_6)
        (item_in_receptacle mug_3 coffeemachine_1)
        (item_in_receptacle mug_3 countertop_1)

        ; Attributes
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

        (receptacle_openable cabinet_2)
        (receptacle_openable cabinet_5)
        (receptacle_openable cabinet_6)
        (receptacle_openable drawer_1)
        (receptacle_openable drawer_2)
        (receptacle_openable drawer_3)
        (receptacle_openable fridge_1)
        (receptacle_openable microwave_1)

        (item_type mug_1 mugtype)
        (item_pickupable mug_1)
        (item_cleanable mug_1)
        (item_heatable mug_1)
        (item_coolable mug_1)

        (item_type mug_2 mugtype)
        (item_pickupable mug_2)
        (item_cleanable mug_2)
        (item_heatable mug_2)
        (item_coolable mug_2)

        (item_type mug_3 mugtype)
        (item_pickupable mug_3)
        (item_cleanable mug_3)
        (item_heatable mug_3)
        (item_coolable mug_3)

        ; Containment compatibility
        (can_contain cabinettype mugtype)
        (can_contain coffeemachinetype mugtype)
        (can_contain countertoptype mugtype)
        (can_contain fridgetype mugtype)
        (can_contain microwavetype mugtype)
        (can_contain shelftype mugtype)
        (can_contain sinkbasintype mugtype)
    )
    ; End init

    ; Begin goal
    (:goal
        (or
            (and
                (item_hot mug_1)
                (or
                    (item_in_receptacle mug_1 cabinet_1)
                    (item_in_receptacle mug_1 cabinet_2)
                    (item_in_receptacle mug_1 cabinet_3)
                    (item_in_receptacle mug_1 cabinet_4)
                    (item_in_receptacle mug_1 cabinet_5)
                    (item_in_receptacle mug_1 cabinet_6)
                )
            )
            (and
                (item_hot mug_2)
                (or
                    (item_in_receptacle mug_2 cabinet_1)
                    (item_in_receptacle mug_2 cabinet_2)
                    (item_in_receptacle mug_2 cabinet_3)
                    (item_in_receptacle mug_2 cabinet_4)
                    (item_in_receptacle mug_2 cabinet_5)
                    (item_in_receptacle mug_2 cabinet_6)
                )
            )
            (and
                (item_hot mug_3)
                (or
                    (item_in_receptacle mug_3 cabinet_1)
                    (item_in_receptacle mug_3 cabinet_2)
                    (item_in_receptacle mug_3 cabinet_3)
                    (item_in_receptacle mug_3 cabinet_4)
                    (item_in_receptacle mug_3 cabinet_5)
                    (item_in_receptacle mug_3 cabinet_6)
                )
            )
        )
    )
    ; End goal
)
