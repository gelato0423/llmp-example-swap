(define (domain alfworld)

    (:requirements :adl)

    ; Begin types
    (:types
        agent location item receptacle rtype otype
    )
    ; End types

    ; Begin constants
    (:constants
        sinkbasintype microwavetype fridgetype - rtype
    )
    ; End constants

    ; Begin predicates
    (:predicates
        (agent_at ?a - agent ?l - location)
        (receptacle_at ?r - receptacle ?l - location)
        (item_in_receptacle ?i - item ?r - receptacle)

        (openable ?r - receptacle)
        (opened ?r - receptacle)
        (pickupable ?i - item)
        (agent_loaded ?a - agent)
        (agent_has_item ?a - agent ?i - item)

        (item_type ?i - item ?ot - otype)
        (receptacle_type ?r - receptacle ?rt - rtype)
        (can_contain ?rt - rtype ?ot - otype)

        (cleanable ?i - item)
        (heatable ?i - item)
        (coolable ?i - item)
        (clean ?i - item)
        (hot ?i - item)
        (cool ?i - item)

        (toggleable ?i - item)
        (is_on ?i - item)
        (toggled ?i - item)
    )
    ; End predicates

    ; Begin actions
    (:action GotoLocation
        :parameters (?a - agent ?from ?to - location ?r - receptacle)
        :precondition (and
            (agent_at ?a ?from)
            (receptacle_at ?r ?to)
            (not (= ?from ?to))
        )
        :effect (and
            (not (agent_at ?a ?from))
            (agent_at ?a ?to)
        )
    )

    (:action OpenObject
        :parameters (?a - agent ?l - location ?r - receptacle)
        :precondition (and
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (openable ?r)
            (not (opened ?r))
        )
        :effect (opened ?r)
    )

    (:action CloseObject
        :parameters (?a - agent ?l - location ?r - receptacle)
        :precondition (and
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (openable ?r)
            (opened ?r)
        )
        :effect (not (opened ?r))
    )

    (:action PickupObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle)
        :precondition (and
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (item_in_receptacle ?i ?r)
            (pickupable ?i)
            (not (agent_loaded ?a))
            (or (not (openable ?r)) (opened ?r))
        )
        :effect (and
            (agent_has_item ?a ?i)
            (agent_loaded ?a)
            (not (item_in_receptacle ?i ?r))
        )
    )

    (:action PutObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle
                     ?ot - otype ?rt - rtype)
        :precondition (and
            (agent_has_item ?a ?i)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (or (not (openable ?r)) (opened ?r))
            (item_type ?i ?ot)
            (receptacle_type ?r ?rt)
            (can_contain ?rt ?ot)
        )
        :effect (and
            (item_in_receptacle ?i ?r)
            (not (agent_has_item ?a ?i))
            (not (agent_loaded ?a))
        )
    )

    (:action CleanObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (cleanable ?i)
            (receptacle_type ?r sinkbasintype)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (agent_has_item ?a ?i)
        )
        :effect (clean ?i)
    )

    (:action HeatObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (heatable ?i)
            (receptacle_type ?r microwavetype)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (agent_has_item ?a ?i)
        )
        :effect (and
            (hot ?i)
            (not (cool ?i))
        )
    )

    (:action CoolObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (coolable ?i)
            (receptacle_type ?r fridgetype)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (agent_has_item ?a ?i)
        )
        :effect (and
            (cool ?i)
            (not (hot ?i))
        )
    )

    (:action ToggleObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle)
        :precondition (and
            (toggleable ?i)
            (item_in_receptacle ?i ?r)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
        )
        :effect (and
            (when (is_on ?i) (not (is_on ?i)))
            (when (not (is_on ?i)) (is_on ?i))
            (toggled ?i)
        )
    )
    ; End actions

    ; Examination goal: (and (agent_has_item ?a ?i) (toggled ?lamp)
    ;                        (item_in_receptacle ?lamp ?r)
    ;                        (agent_at ?a ?l) (receptacle_at ?r ?l))
)
