(define (problem scene_122)
    (:domain alfworld)

    ; Begin objects
    (:objects
        agent1 - agent
        loc_0 loc_1 loc_2 loc_3 loc_4 loc_5 loc_6 loc_7 loc_8 loc_9
        loc_10 loc_11 loc_12 loc_13 loc_14 loc_15 loc_16 loc_17 loc_18
        loc_19 loc_20 loc_21 loc_22 loc_23 loc_24 - location
        armchair_1 cabinet_1 cabinet_2 cabinet_3 cabinet_4
        drawer_1 drawer_2 drawer_3 drawer_4 drawer_5
        dresser_1 garbagecan_1 safe_1
        shelf_1 shelf_2 shelf_3 shelf_4 shelf_5 shelf_6
        shelf_7 shelf_8 shelf_9 shelf_10 shelf_11 shelf_12
        sidetable_1 sofa_1 - receptacle
        keychain_1 keychain_2 keychain_3 keychain_4 - item
        keychaintype - otype
        armchairtype cabinettype drawertype dressertype garbagecantype
        safetype shelftype sidetabletype sofatype - rtype
    )
    ; End objects

    ; Begin init
    (:init
        ; Connections
        ; All locations are directly reachable; no connection facts are needed.

        ; Positions
        (agent_at agent1 loc_0)
        (receptacle_at armchair_1 loc_1)
        (receptacle_at cabinet_1 loc_2)
        (receptacle_at cabinet_2 loc_2)
        (receptacle_at cabinet_3 loc_3)
        (receptacle_at cabinet_4 loc_3)
        (receptacle_at drawer_1 loc_4)
        (receptacle_at drawer_2 loc_5)
        (receptacle_at drawer_3 loc_6)
        (receptacle_at drawer_4 loc_7)
        (receptacle_at drawer_5 loc_8)
        (receptacle_at dresser_1 loc_9)
        (receptacle_at garbagecan_1 loc_10)
        (receptacle_at safe_1 loc_11)
        (receptacle_at shelf_1 loc_12)
        (receptacle_at shelf_2 loc_13)
        (receptacle_at shelf_3 loc_13)
        (receptacle_at shelf_4 loc_14)
        (receptacle_at shelf_5 loc_15)
        (receptacle_at shelf_6 loc_16)
        (receptacle_at shelf_7 loc_17)
        (receptacle_at shelf_8 loc_18)
        (receptacle_at shelf_9 loc_19)
        (receptacle_at shelf_10 loc_20)
        (receptacle_at shelf_11 loc_21)
        (receptacle_at shelf_12 loc_22)
        (receptacle_at sidetable_1 loc_23)
        (receptacle_at sofa_1 loc_24)

        (item_in_receptacle keychain_1 dresser_1)
        (item_in_receptacle keychain_2 dresser_1)
        (item_in_receptacle keychain_3 drawer_4)
        (item_in_receptacle keychain_4 sofa_1)

        ; Attributes
        (receptacle_type armchair_1 armchairtype)
        (receptacle_type cabinet_1 cabinettype)
        (receptacle_type cabinet_2 cabinettype)
        (receptacle_type cabinet_3 cabinettype)
        (receptacle_type cabinet_4 cabinettype)
        (receptacle_type drawer_1 drawertype)
        (receptacle_type drawer_2 drawertype)
        (receptacle_type drawer_3 drawertype)
        (receptacle_type drawer_4 drawertype)
        (receptacle_type drawer_5 drawertype)
        (receptacle_type dresser_1 dressertype)
        (receptacle_type garbagecan_1 garbagecantype)
        (receptacle_type safe_1 safetype)
        (receptacle_type shelf_1 shelftype)
        (receptacle_type shelf_2 shelftype)
        (receptacle_type shelf_3 shelftype)
        (receptacle_type shelf_4 shelftype)
        (receptacle_type shelf_5 shelftype)
        (receptacle_type shelf_6 shelftype)
        (receptacle_type shelf_7 shelftype)
        (receptacle_type shelf_8 shelftype)
        (receptacle_type shelf_9 shelftype)
        (receptacle_type shelf_10 shelftype)
        (receptacle_type shelf_11 shelftype)
        (receptacle_type shelf_12 shelftype)
        (receptacle_type sidetable_1 sidetabletype)
        (receptacle_type sofa_1 sofatype)

        (receptacle_openable cabinet_1)
        (receptacle_openable cabinet_2)
        (receptacle_openable cabinet_3)
        (receptacle_openable cabinet_4)
        (receptacle_openable drawer_1)
        (receptacle_openable drawer_2)
        (receptacle_openable drawer_3)
        (receptacle_openable drawer_4)
        (receptacle_openable drawer_5)
        (receptacle_openable safe_1)

        (item_type keychain_1 keychaintype)
        (item_type keychain_2 keychaintype)
        (item_type keychain_3 keychaintype)
        (item_type keychain_4 keychaintype)
        (item_pickupable keychain_1)
        (item_pickupable keychain_2)
        (item_pickupable keychain_3)
        (item_pickupable keychain_4)

        (can_contain armchairtype keychaintype)
        (can_contain drawertype keychaintype)
        (can_contain dressertype keychaintype)
        (can_contain safetype keychaintype)
        (can_contain shelftype keychaintype)
        (can_contain sidetabletype keychaintype)
        (can_contain sofatype keychaintype)
    )
    ; End init

    ; Begin goal
    (:goal
        (and
            (item_in_receptacle keychain_1 safe_1)
            (item_in_receptacle keychain_2 safe_1)
        )
    )
    ; End goal
)
