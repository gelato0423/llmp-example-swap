(define (problem scene_134)
    (:domain alfworld)

    ; Begin objects
    (:objects
        agent1 - agent
        loc_0 loc_1 loc_2 loc_3 loc_4 loc_5 loc_6 loc_7
        loc_8 loc_9 loc_10 loc_11 loc_12 loc_13 - location
        cabinet_1 cabinet_2 cabinet_3 cabinet_4 countertop_1 garbagecan_1
        handtowelholder_1 handtowelholder_2 sinkbasin_1 sinkbasin_2
        toilet_1 toiletpaperhanger_1 towelholder_1 - receptacle
        toiletpaper_1 toiletpaper_3 - item
        cabinettype countertoptype garbagecantype handtowelholdertype
        toilettype toiletpaperhangertype towelholdertype - rtype
        toiletpapertype - otype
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
        (receptacle_at countertop_1 loc_5)
        (receptacle_at garbagecan_1 loc_6)
        (receptacle_at handtowelholder_1 loc_7)
        (receptacle_at handtowelholder_2 loc_8)
        (receptacle_at sinkbasin_1 loc_9)
        (receptacle_at sinkbasin_2 loc_10)
        (receptacle_at toilet_1 loc_11)
        (receptacle_at toiletpaperhanger_1 loc_12)
        (receptacle_at towelholder_1 loc_13)
        (item_in_receptacle toiletpaper_1 countertop_1)
        (item_in_receptacle toiletpaper_3 toilet_1)

        ; Attributes
        (receptacle_openable cabinet_1)
        (receptacle_openable cabinet_2)
        (receptacle_openable cabinet_3)
        (receptacle_openable cabinet_4)
        (item_pickupable toiletpaper_1)
        (item_pickupable toiletpaper_3)

        ; Types
        (receptacle_type cabinet_1 cabinettype)
        (receptacle_type cabinet_2 cabinettype)
        (receptacle_type cabinet_3 cabinettype)
        (receptacle_type cabinet_4 cabinettype)
        (receptacle_type countertop_1 countertoptype)
        (receptacle_type garbagecan_1 garbagecantype)
        (receptacle_type handtowelholder_1 handtowelholdertype)
        (receptacle_type handtowelholder_2 handtowelholdertype)
        (receptacle_type sinkbasin_1 sinkbasintype)
        (receptacle_type sinkbasin_2 sinkbasintype)
        (receptacle_type toilet_1 toilettype)
        (receptacle_type toiletpaperhanger_1 toiletpaperhangertype)
        (receptacle_type towelholder_1 towelholdertype)
        (item_type toiletpaper_1 toiletpapertype)
        (item_type toiletpaper_3 toiletpapertype)

        ; Containment compatibility
        (can_contain cabinettype toiletpapertype)
        (can_contain countertoptype toiletpapertype)
        (can_contain garbagecantype toiletpapertype)
        (can_contain toiletpaperhangertype toiletpapertype)
        (can_contain toilettype toiletpapertype)
    )
    ; End init

    ; Begin goal
    (:goal
        (or
            (and
                (item_in_receptacle toiletpaper_1 cabinet_1)
                (item_in_receptacle toiletpaper_3 cabinet_1)
            )
            (and
                (item_in_receptacle toiletpaper_1 cabinet_2)
                (item_in_receptacle toiletpaper_3 cabinet_2)
            )
            (and
                (item_in_receptacle toiletpaper_1 cabinet_3)
                (item_in_receptacle toiletpaper_3 cabinet_3)
            )
            (and
                (item_in_receptacle toiletpaper_1 cabinet_4)
                (item_in_receptacle toiletpaper_3 cabinet_4)
            )
        )
    )
    ; End goal
)
