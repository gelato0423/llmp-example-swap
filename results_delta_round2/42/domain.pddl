(define (domain alfworld)

    (:requirements :strips :typing :adl :derived-predicates)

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
        (agent_holds ?a - agent ?i - item)
        (agent_loaded ?a - agent)

        (receptacle_openable ?r - receptacle)
        (receptacle_opened ?r - receptacle)
        (item_pickupable ?i - item)
        (item_type ?i - item ?ot - otype)
        (receptacle_type ?r - receptacle ?rt - rtype)
        (can_contain ?rt - rtype ?ot - otype)

        (item_cleanable ?i - item)
        (item_heatable ?i - item)
        (item_coolable ?i - item)
        (item_clean ?i - item)
        (item_hot ?i - item)
        (item_cool ?i - item)

        (item_toggleable ?i - item)
        (item_on ?i - item)
        (item_toggled ?i - item)
        (item_is_lamp ?i - item)
        (examining_with_lamp ?a - agent ?i - item ?lamp - item)
    )
    ; End predicates

    ; Begin derived predicates
    (:derived (examining_with_lamp ?a - agent ?i - item ?lamp - item)
        (and
            (agent_holds ?a ?i)
            (item_is_lamp ?lamp)
            (item_toggled ?lamp)
            (exists (?l - location ?r - receptacle)
                (and
                    (agent_at ?a ?l)
                    (receptacle_at ?r ?l)
                    (item_in_receptacle ?lamp ?r)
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
            (receptacle_openable ?r)
            (not (receptacle_opened ?r))
        )
        :effect (receptacle_opened ?r)
    )

    (:action CloseObject
        :parameters (?a - agent ?l - location ?r - receptacle)
        :precondition (and
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (receptacle_openable ?r)
            (receptacle_opened ?r)
        )
        :effect (not (receptacle_opened ?r))
    )

    (:action PickupObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle)
        :precondition (and
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (item_pickupable ?i)
            (item_in_receptacle ?i ?r)
            (not (agent_loaded ?a))
            (or
                (not (receptacle_openable ?r))
                (receptacle_opened ?r)
            )
        )
        :effect (and
            (agent_holds ?a ?i)
            (agent_loaded ?a)
            (not (item_in_receptacle ?i ?r))
        )
    )

    (:action PutObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle
                     ?ot - otype ?rt - rtype)
        :precondition (and
            (agent_holds ?a ?i)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (or
                (not (receptacle_openable ?r))
                (receptacle_opened ?r)
            )
            (item_type ?i ?ot)
            (receptacle_type ?r ?rt)
            (can_contain ?rt ?ot)
        )
        :effect (and
            (item_in_receptacle ?i ?r)
            (not (agent_holds ?a ?i))
            (not (agent_loaded ?a))
        )
    )

    (:action CleanObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (item_cleanable ?i)
            (receptacle_type ?r sinkbasintype)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (agent_holds ?a ?i)
        )
        :effect (item_clean ?i)
    )

    (:action HeatObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (item_heatable ?i)
            (receptacle_type ?r microwavetype)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (agent_holds ?a ?i)
        )
        :effect (and
            (item_hot ?i)
            (not (item_cool ?i))
        )
    )

    (:action CoolObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (item_coolable ?i)
            (receptacle_type ?r fridgetype)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (agent_holds ?a ?i)
        )
        :effect (and
            (item_cool ?i)
            (not (item_hot ?i))
        )
    )

    (:action ToggleObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle)
        :precondition (and
            (item_toggleable ?i)
            (item_in_receptacle ?i ?r)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
        )
        :effect (and
            (when (item_on ?i)
                (not (item_on ?i))
            )
            (when (not (item_on ?i))
                (item_on ?i)
            )
            (item_toggled ?i)
        )
    )
    ; End actions

)
