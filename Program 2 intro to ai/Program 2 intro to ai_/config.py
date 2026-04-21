"""
Configuration module for SLA scheduling system
Defines all activities, rooms, times, and facilitators
"""


class Config:
    """Configuration class containing all constants and data structures"""
    
    # Genetic Algorithm Parameters
    POPULATION_SIZE = 250
    INITIAL_MUTATION_RATE = 0.01
    MIN_GENERATIONS = 100
    IMPROVEMENT_THRESHOLD = 0.01  # 1%
    
    # Time slots (24-hour format)
    TIMES = [
        "08:00", "09:00", "10:00", "11:00", "12:00", "13:00"
    ]
    
    # All rooms with their capacities
    ROOMS = {
        "Beach 201": 18,
        "Beach 301": 25,
        "Frank 119": 95,
        "Loft 206": 55,
        "Loft 310": 48,
        "James 325": 110,
        "Roman 201": 40,
        "Roman 216": 80,
        "Slater 003": 32,
    }
    
    # Facilitators
    FACILITATORS = [
        "Lock", "Glen", "Banks", "Richards", "Shaw",
        "Singer", "Uther", "Tyler", "Numen", "Zeldin"
    ]
    
    # Activities with their constraints
    ACTIVITIES = {
        "SLA101A": {
            "enrollment": 40,
            "preferred_facilitators": ["Glen", "Lock", "Banks"],
            "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
            "section": "A",
            "base_activity": "SLA101"
        },
        "SLA101B": {
            "enrollment": 35,
            "preferred_facilitators": ["Glen", "Lock", "Banks"],
            "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
            "section": "B",
            "base_activity": "SLA101"
        },
        "SLA191A": {
            "enrollment": 45,
            "preferred_facilitators": ["Glen", "Lock", "Banks"],
            "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
            "section": "A",
            "base_activity": "SLA191"
        },
        "SLA191B": {
            "enrollment": 40,
            "preferred_facilitators": ["Glen", "Lock", "Banks"],
            "other_facilitators": ["Numen", "Richards", "Shaw", "Singer"],
            "section": "B",
            "base_activity": "SLA191"
        },
        "SLA201": {
            "enrollment": 60,
            "preferred_facilitators": ["Glen", "Banks", "Zeldin", "Lock", "Singer"],
            "other_facilitators": ["Richards", "Uther", "Shaw"],
            "section": None,
            "base_activity": "SLA201"
        },
        "SLA291": {
            "enrollment": 50,
            "preferred_facilitators": ["Glen", "Banks", "Zeldin", "Lock", "Singer"],
            "other_facilitators": ["Richards", "Uther", "Shaw"],
            "section": None,
            "base_activity": "SLA291"
        },
        "SLA303": {
            "enrollment": 25,
            "preferred_facilitators": ["Glen", "Zeldin"],
            "other_facilitators": ["Banks"],
            "section": None,
            "base_activity": "SLA303"
        },
        "SLA304": {
            "enrollment": 20,
            "preferred_facilitators": ["Singer", "Uther"],
            "other_facilitators": ["Richards"],
            "section": None,
            "base_activity": "SLA304"
        },
        "SLA394": {
            "enrollment": 15,
            "preferred_facilitators": ["Tyler", "Singer"],
            "other_facilitators": ["Richards", "Zeldin"],
            "section": None,
            "base_activity": "SLA394"
        },
        "SLA449": {
            "enrollment": 30,
            "preferred_facilitators": ["Tyler", "Zeldin", "Uther"],
            "other_facilitators": ["Zeldin", "Shaw"],
            "section": None,
            "base_activity": "SLA449"
        },
        "SLA451": {
            "enrollment": 90,
            "preferred_facilitators": ["Lock", "Banks", "Zeldin"],
            "other_facilitators": ["Tyler", "Singer", "Shaw", "Glen"],
            "section": None,
            "base_activity": "SLA451"
        },
    }
    
    # Building associations for rooms
    BUILDING_MAPPING = {
        "Beach 201": "Beach",
        "Beach 301": "Beach",
        "Frank 119": "Frank",
        "Loft 206": "Loft",
        "Loft 310": "Loft",
        "James 325": "James",
        "Roman 201": "Roman",
        "Roman 216": "Roman",
        "Slater 003": "Slater",
    }
    
    # Dr. Tyler's constraints
    TYLER_MIN_ACTIVITIES = 1  # No penalty if < 2 activities
    
    @classmethod
    def get_activity_names(cls):
        """Get list of all activity names"""
        return list(cls.ACTIVITIES.keys())
    
    @classmethod
    def get_room_names(cls):
        """Get list of all room names"""
        return list(cls.ROOMS.keys())
    
    @classmethod
    def get_building(cls, room_name):
        """Get building name for a given room"""
        return cls.BUILDING_MAPPING.get(room_name, "Unknown")
