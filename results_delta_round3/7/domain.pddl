(define (domain alfworld)
    (:requirements :adl :derived-predicates)

    ; Begin types
    (:types
        agent location item receptacle otype rtype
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
        (in_receptacle ?i - item ?r - receptacle)
        (holds ?a - agent ?i - item)
        (agent_loaded ?a - agent)

        (openable ?r - receptacle)
        (opened ?r - receptacle)
        (pickupable ?i - item)
        (cleanable ?i - item)
        (heatable ?i - item)
        (coolable ?i - item)
        (toggleable ?i - item)

        (item_type ?i - item ?ot - otype)
        (receptacle_type ?r - receptacle ?rt - rtype)
        (can_contain ?rt - rtype ?ot - otype)

        (clean ?i - item)
        (hot ?i - item)
        (cool ?i - item)
        (switched_on ?i - item)
        (toggled ?i - item)

        (is_lamp ?i - item)
        (examining_with_lamp ?a - agent ?i - item ?lamp - item)
    )
    ; End predicates

    ; Begin derived predicates
    (:derived (examining_with_lamp ?a - agent ?i - item ?lamp - item)
        (and
            (holds ?a ?i)
            (is_lamp ?lamp)
            (toggled ?lamp)
            (exists (?l - location ?r - receptacle)
                (and
                    (agent_at ?a ?l)
                    (receptacle_at ?r ?l)
                    (in_receptacle ?lamp ?r)
                )
            )
        )
    )
    ; End derived predicates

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
            (pickupable ?i)
            (in_receptacle ?i ?r)
            (not (agent_loaded ?a))
            (or (not (openable ?r)) (opened ?r))
        )
        :effect (and
            (holds ?a ?i)
            (agent_loaded ?a)
            (not (in_receptacle ?i ?r))
        )
    )

    (:action PutObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle
                     ?ot - otype ?rt - rtype)
        :precondition (and
            (holds ?a ?i)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (or (not (openable ?r)) (opened ?r))
            (item_type ?i ?ot)
            (receptacle_type ?r ?rt)
            (can_contain ?rt ?ot)
        )
        :effect (and
            (in_receptacle ?i ?r)
            (not (holds ?a ?i))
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
            (holds ?a ?i)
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
            (holds ?a ?i)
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
            (holds ?a ?i)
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
            (in_receptacle ?i ?r)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
        )
        :effect (and
            (when (switched_on ?i) (not (switched_on ?i)))
            (when (not (switched_on ?i)) (switched_on ?i))
            (toggled ?i)
        )
    )
    ; End actions
)
