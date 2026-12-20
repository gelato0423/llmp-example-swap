(define (problem scene_7)
    (:domain alfworld)

    ; Begin objects
    (:objects
        agent1 - agent
        loc_0 loc_1 loc_2 loc_3 loc_4 loc_5 loc_6 loc_7 loc_8
        loc_9 loc_10 loc_11 loc_12 loc_13 loc_14 loc_15 loc_16 loc_17 - location
        bed_1 desk_1 desk_2 drawer_1 drawer_2 drawer_3 drawer_4 drawer_5 drawer_6
        garbagecan_1 laundryhamper_1 safe_1 shelf_1 shelf_2 shelf_3
        shelf_4 shelf_5 shelf_6 - receptacle
        bowl_1 desklamp_1 - item
        bedtype desktype drawertype garbagecantype laundryhampertype
        safetype shelftype - rtype
        bowltype desklamptype - otype
    )
    ; End objects

    ; Begin init
    (:init
        ; Positions
        (agent_at agent1 loc_0)
        (receptacle_at bed_1 loc_1)
        (receptacle_at desk_1 loc_2)
        (receptacle_at desk_2 loc_3)
        (receptacle_at drawer_1 loc_4)
        (receptacle_at drawer_2 loc_5)
        (receptacle_at drawer_3 loc_5)
        (receptacle_at drawer_4 loc_6)
        (receptacle_at drawer_5 loc_7)
        (receptacle_at drawer_6 loc_8)
        (receptacle_at garbagecan_1 loc_9)
        (receptacle_at laundryhamper_1 loc_10)
        (receptacle_at safe_1 loc_11)
        (receptacle_at shelf_1 loc_12)
        (receptacle_at shelf_2 loc_13)
        (receptacle_at shelf_3 loc_14)
        (receptacle_at shelf_4 loc_15)
        (receptacle_at shelf_5 loc_16)
        (receptacle_at shelf_6 loc_17)
        (item_in_receptacle bowl_1 desk_2)
        (item_in_receptacle desklamp_1 desk_1)
        (item_in_receptacle desklamp_1 shelf_3)

        ; Attributes
        (receptacle_type bed_1 bedtype)
        (receptacle_type desk_1 desktype)
        (receptacle_type desk_2 desktype)
        (receptacle_type drawer_1 drawertype)
        (receptacle_type drawer_2 drawertype)
        (receptacle_type drawer_3 drawertype)
        (receptacle_type drawer_4 drawertype)
        (receptacle_type drawer_5 drawertype)
        (receptacle_type drawer_6 drawertype)
        (receptacle_type garbagecan_1 garbagecantype)
        (receptacle_type laundryhamper_1 laundryhampertype)
        (receptacle_type safe_1 safetype)
        (receptacle_type shelf_1 shelftype)
        (receptacle_type shelf_2 shelftype)
        (receptacle_type shelf_3 shelftype)
        (receptacle_type shelf_4 shelftype)
        (receptacle_type shelf_5 shelftype)
        (receptacle_type shelf_6 shelftype)

        (receptacle_openable drawer_1)
        (receptacle_openable drawer_4)
        (receptacle_openable drawer_6)
        (receptacle_openable safe_1)

        (item_type bowl_1 bowltype)
        (item_pickupable bowl_1)
        (item_cleanable bowl_1)
        (item_coolable bowl_1)
        (item_type desklamp_1 desklamptype)
        (item_toggleable desklamp_1)

        (can_contain desktype bowltype)
        (can_contain shelftype bowltype)
    )
    ; End init

    ; Begin goal
    (:goal
        (and
            (agent_holds agent1 bowl_1)
            (item_toggled desklamp_1)
            (or
                (and
                    (agent_at agent1 loc_2)
                    (item_in_receptacle desklamp_1 desk_1)
                )
                (and
                    (agent_at agent1 loc_14)
                    (item_in_receptacle desklamp_1 shelf_3)
                )
            )
        )
    )
    ; End goal
)
