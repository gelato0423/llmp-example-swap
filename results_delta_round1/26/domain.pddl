(define (domain alfworld)

    (:requirements :strips :typing :adl)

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
        (item_in ?i - item ?r - receptacle)
        (agent_holds ?a - agent ?i - item)
        (agent_loaded ?a - agent)

        (receptacle_has_type ?r - receptacle ?rt - rtype)
        (item_has_type ?i - item ?ot - otype)
        (can_contain ?rt - rtype ?ot - otype)

        (openable ?r - receptacle)
        (opened ?r - receptacle)
        (pickupable ?i - item)
        (cleanable ?i - item)
        (heatable ?i - item)
        (coolable ?i - item)
        (toggleable ?i - item)

        (clean ?i - item)
        (hot ?i - item)
        (cool ?i - item)
        (on ?i - item)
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
            (pickupable ?i)
            (item_in ?i ?r)
            (not (agent_loaded ?a))
            (or (not (openable ?r)) (opened ?r))
        )
        :effect (and
            (agent_holds ?a ?i)
            (agent_loaded ?a)
            (not (item_in ?i ?r))
        )
    )

    (:action PutObject
        :parameters (
            ?a - agent ?l - location ?i - item ?r - receptacle
            ?ot - otype ?rt - rtype
        )
        :precondition (and
            (agent_holds ?a ?i)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (or (not (openable ?r)) (opened ?r))
            (item_has_type ?i ?ot)
            (receptacle_has_type ?r ?rt)
            (can_contain ?rt ?ot)
        )
        :effect (and
            (item_in ?i ?r)
            (not (agent_holds ?a ?i))
            (not (agent_loaded ?a))
        )
    )

    (:action CleanObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (cleanable ?i)
            (receptacle_has_type ?r sinkbasintype)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (agent_holds ?a ?i)
        )
        :effect (clean ?i)
    )

    (:action HeatObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (heatable ?i)
            (receptacle_has_type ?r microwavetype)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (agent_holds ?a ?i)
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
            (receptacle_has_type ?r fridgetype)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
            (agent_holds ?a ?i)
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
            (item_in ?i ?r)
            (agent_at ?a ?l)
            (receptacle_at ?r ?l)
        )
        :effect (and
            (when (on ?i) (not (on ?i)))
            (when (not (on ?i)) (on ?i))
            (toggled ?i)
        )
    )
    ; End actions

    ; To examine an item, the problem goal requires the agent to hold it
    ; and be at the same location as a receptacle containing a toggled lamp.
)
