(define (problem scene_54)
    (:domain alfworld)

    ; Begin objects
    (:objects
        agent1 - agent

        loc_0 loc_1 loc_2 loc_3 loc_4 loc_5 loc_6 loc_7 loc_8
        loc_9 loc_10 loc_11 loc_12 loc_13 loc_14 loc_15 loc_16
        loc_17 loc_18 loc_19 loc_20 loc_21 loc_22 - location

        cabinet_1 cabinet_2 cabinet_3 cabinet_4 cabinet_5 cabinet_6
        coffeemachine_1 countertop_1 countertop_2 countertop_3
        drawer_1 drawer_2 drawer_3 fridge_1 garbagecan_1 microwave_1
        shelf_1 shelf_2 shelf_3 sinkbasin_1
        stoveburner_1 stoveburner_2 stoveburner_3 stoveburner_4
        toaster_1 - receptacle

        cabinettype coffeemachinetype countertoptype drawertype
        garbagecantype shelftype stoveburnertype toastertype - rtype

        knife_1 knife_2 - item
        knifetype - otype
    )
    ; End objects

    ; Begin init
    (:init
        ; Connections
        ; All locations are directly reachable under GotoLocation.

        ; Positions
        (agent-at agent1 loc_0)
        (receptacle-at cabinet_1 loc_1)
        (receptacle-at cabinet_2 loc_2)
        (receptacle-at cabinet_3 loc_3)
        (receptacle-at cabinet_4 loc_4)
        (receptacle-at cabinet_5 loc_5)
        (receptacle-at cabinet_6 loc_6)
        (receptacle-at coffeemachine_1 loc_7)
        (receptacle-at countertop_1 loc_7)
        (receptacle-at countertop_2 loc_8)
        (receptacle-at countertop_3 loc_9)
        (receptacle-at drawer_1 loc_10)
        (receptacle-at drawer_2 loc_11)
        (receptacle-at drawer_3 loc_12)
        (receptacle-at fridge_1 loc_13)
        (receptacle-at garbagecan_1 loc_14)
        (receptacle-at microwave_1 loc_15)
        (receptacle-at shelf_1 loc_16)
        (receptacle-at shelf_2 loc_17)
        (receptacle-at shelf_3 loc_18)
        (receptacle-at sinkbasin_1 loc_19)
        (receptacle-at stoveburner_1 loc_20)
        (receptacle-at stoveburner_2 loc_21)
        (receptacle-at stoveburner_3 loc_20)
        (receptacle-at stoveburner_4 loc_21)
        (receptacle-at toaster_1 loc_22)
        (item-in-receptacle knife_1 countertop_2)
        (item-in-receptacle knife_2 countertop_3)

        ; Attributes
        (receptacle-type cabinet_1 cabinettype)
        (receptacle-type cabinet_2 cabinettype)
        (receptacle-type cabinet_3 cabinettype)
        (receptacle-type cabinet_4 cabinettype)
        (receptacle-type cabinet_5 cabinettype)
        (receptacle-type cabinet_6 cabinettype)
        (receptacle-type coffeemachine_1 coffeemachinetype)
        (receptacle-type countertop_1 countertoptype)
        (receptacle-type countertop_2 countertoptype)
        (receptacle-type countertop_3 countertoptype)
        (receptacle-type drawer_1 drawertype)
        (receptacle-type drawer_2 drawertype)
        (receptacle-type drawer_3 drawertype)
        (receptacle-type fridge_1 fridgetype)
        (receptacle-type garbagecan_1 garbagecantype)
        (receptacle-type microwave_1 microwavetype)
        (receptacle-type shelf_1 shelftype)
        (receptacle-type shelf_2 shelftype)
        (receptacle-type shelf_3 shelftype)
        (receptacle-type sinkbasin_1 sinkbasintype)
        (receptacle-type stoveburner_1 stoveburnertype)
        (receptacle-type stoveburner_2 stoveburnertype)
        (receptacle-type stoveburner_3 stoveburnertype)
        (receptacle-type stoveburner_4 stoveburnertype)
        (receptacle-type toaster_1 toastertype)

        (receptacle-openable cabinet_2)
        (receptacle-openable cabinet_5)
        (receptacle-openable cabinet_6)
        (receptacle-openable drawer_1)
        (receptacle-openable drawer_2)
        (receptacle-openable drawer_3)
        (receptacle-openable fridge_1)
        (receptacle-openable microwave_1)

        (item-type knife_1 knifetype)
        (item-type knife_2 knifetype)
        (item-pickupable knife_1)
        (item-pickupable knife_2)
        (item-cleanable knife_1)
        (item-cleanable knife_2)

        (can-contain countertoptype knifetype)
        (can-contain drawertype knifetype)
        (can-contain sinkbasintype knifetype)
    )
    ; End init

    ; Begin goal
    (:goal
        (not (and
            (not (and (item-clean knife_1)
                      (item-in-receptacle knife_1 countertop_1)))
            (not (and (item-clean knife_1)
                      (item-in-receptacle knife_1 countertop_2)))
            (not (and (item-clean knife_1)
                      (item-in-receptacle knife_1 countertop_3)))
            (not (and (item-clean knife_2)
                      (item-in-receptacle knife_2 countertop_1)))
            (not (and (item-clean knife_2)
                      (item-in-receptacle knife_2 countertop_2)))
            (not (and (item-clean knife_2)
                      (item-in-receptacle knife_2 countertop_3)))
        ))
    )
    ; End goal
)
