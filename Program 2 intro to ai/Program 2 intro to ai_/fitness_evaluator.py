"""
Fitness evaluation module for SLA scheduling
Implements the comprehensive fitness function based on constraints
"""

from os import times
from time import time

from config import Config


class FitnessEvaluator:
    """Evaluates fitness of schedules based on constraints"""
    
    def __init__(self, config):
        self.config = config
    
    def evaluate_schedule(self, schedule):
        """
        Evaluate fitness of entire schedule
        
        Args:
            schedule: dict mapping activity names to {time, room, facilitator}
        
        Returns:
            float: Total fitness score
        """
        total_fitness = 0.0
        
        for activity_name, assignment in schedule.items():
            fitness = self._evaluate_activity(activity_name, assignment, schedule)
            total_fitness += fitness
        
        return total_fitness
    
    def _evaluate_activity(self, activity_name, assignment, schedule):
        """Evaluate fitness of a single activity"""
        fitness = 0.0
        
        room = assignment['room']
        time = assignment['time']
        facilitator = assignment['facilitator']
        
        # Room conflict check
        fitness += self._check_room_conflicts(activity_name, time, room, schedule)
        
        # Room size check
        fitness += self._check_room_size(activity_name, room)
        
        # Facilitator preference check
        fitness += self._check_facilitator_preference(activity_name, facilitator)
        
        # Facilitator load check
        fitness += self._check_facilitator_load(activity_name, facilitator, time, schedule)
        
        # Activity-specific adjustments
        fitness += self._check_activity_specific(activity_name, assignment, schedule)
        
        return fitness
    
    def _check_room_conflicts(self, activity_name, time, room, schedule):
        """Check for room conflicts (same time, same room)"""
        for other_activity, other_assignment in schedule.items():
            if activity_name != other_activity:
                if other_assignment['time'] == time and other_assignment['room'] == room:
                    return -0.5
        return 0.0
    
    def _check_room_size(self, activity_name, room):
        """Check room capacity constraints"""
        enrollment = self.config.ACTIVITIES[activity_name]['enrollment']
        room_capacity = self.config.ROOMS[room]
        
        if room_capacity < enrollment:
            # Room too small
            return -0.5
        elif room_capacity > enrollment * 3:
            # Room more than 3 times capacity
            return -0.4
        elif room_capacity > enrollment * 1.5:
            # Room more than 1.5 times capacity
            return -0.2
        else:
            # Room is appropriate
            return 0.3
    
    def _check_facilitator_preference(self, activity_name, facilitator):
        """Check facilitator preference level"""
        activity_data = self.config.ACTIVITIES[activity_name]
        
        if facilitator in activity_data['preferred_facilitators']:
            return 0.5
        elif facilitator in activity_data['other_facilitators']:
            return 0.2
        else:
            # Any other facilitator
            return -0.1
    
    def _check_facilitator_load(self, activity_name, facilitator, time, schedule):
        """Check facilitator load constraints"""
        fitness = 0.0
        
        # Count activities for this facilitator at this time slot
        activities_at_time = sum(
            1 for activity, assignment in schedule.items()
            if assignment['facilitator'] == facilitator and assignment['time'] == time
        )
        
        if activities_at_time == 1:
            fitness += 0.2
        elif activities_at_time > 1:
            fitness -= 0.2
        
        # Count total activities for facilitator
        total_activities = sum(
            1 for activity, assignment in schedule.items()
            if assignment['facilitator'] == facilitator
        )
        
        if total_activities > 4:
            fitness -= 0.5
        elif total_activities < 3 and facilitator != "Tyler":
            fitness -= 0.4
        elif facilitator == "Tyler" and total_activities < 2:
            # Tyler has other commitments - no penalty if < 2 activities
            pass
        
        # Check consecutive time slots
        fitness += self._check_consecutive_times(facilitator, time, schedule)
        
        return fitness
    
    def _check_consecutive_times(self, facilitator, time, schedule):
        """Facilitator in consecutive slots: same rules as SLA 101/191 consecutive"""
        times = self.config.TIMES
        if time not in times:
            return 0.0
        time_idx = times.index(time)        
        
        fitness = 0.0
        current_room = None
        for act, asn in schedule.items():
            if asn['facilitator'] == facilitator and asn['time'] == time:
                current_room = asn['room']
                break
        if current_room is None:
            return 0.0
        
        for other_act, other_asn in schedule.items():
            if other_asn['facilitator'] != facilitator or other_asn['time'] == time:
                continue
            other_idx = times.index(other_asn['time']) if other_asn['time'] in times else -1
            if other_idx == time_idx + 1:  # consecutive (next slot only, avoid double-count)
                fitness += 0.5
                cur_b = self.config.get_building(current_room)
                oth_b = self.config.get_building(other_asn['room'])
                in_rb = lambda b: b in ["Roman", "Beach"]
                if in_rb(cur_b) != in_rb(oth_b):
                    fitness -= 0.4
    
        return fitness


    def _check_activity_specific(self, activity_name, assignment, schedule):
        """Check activity-specific constraints"""
        fitness = 0.0
        base_activity = self.config.ACTIVITIES[activity_name]['base_activity']
        
        if activity_name == "SLA101A":
            fitness += self._check_sla_101(schedule)
        if activity_name == "SLA191A":
            fitness += self._check_sla_191(schedule)
        if activity_name == "SLA101A":
            fitness += self._check_sla_101_191_interaction(activity_name, assignment, schedule)
        
        return fitness
    
    def _check_sla_101(self, schedule):
        """Check SLA101 section constraints"""
        fitness = 0.0
        
        sla101_a = schedule.get("SLA101A")
        sla101_b = schedule.get("SLA101B")
        
        if sla101_a and sla101_b:
            time_diff = self._get_time_difference(sla101_a['time'], sla101_b['time'])
            
            if time_diff > 4:
                # More than 4 hours apart
                fitness += 0.5
            elif sla101_a['time'] == sla101_b['time']:
                # Same time slot
                fitness -= 0.5
        
        return fitness
    
    def _check_sla_191(self, schedule):
        """Check SLA191 section constraints"""
        fitness = 0.0
        
        sla191_a = schedule.get("SLA191A")
        sla191_b = schedule.get("SLA191B")
        
        if sla191_a and sla191_b:
            time_diff = self._get_time_difference(sla191_a['time'], sla191_b['time'])
            
            if time_diff > 4:
                # More than 4 hours apart
                fitness += 0.5
            elif sla191_a['time'] == sla191_b['time']:
                # Same time slot
                fitness -= 0.5
        
        return fitness
    
    def _check_sla_101_191_interaction(self, activity_name, assignment, schedule):
        """Check SLA101/191 interaction constraints"""
        fitness = 0.0
        base_activity = self.config.ACTIVITIES[activity_name]['base_activity']
        
        if base_activity not in ["SLA101", "SLA191"]:
            return 0.0
        
        current_time = assignment['time']
        current_room = assignment['room']
        
        # Find opposite group (101 if 191, 191 if 101)
        opposite_base = "SLA191" if base_activity == "SLA101" else "SLA101"
        
        for other_activity, other_assignment in schedule.items():
            other_base = self.config.ACTIVITIES[other_activity]['base_activity']
            if other_base != opposite_base:
                continue
            
            other_time = other_assignment['time']
            other_room = other_assignment['room']
            time_diff = self._get_time_difference(current_time, other_time)
            
            if time_diff == 1:
                # Consecutive time slots
                fitness += 0.5
                
                # Check building proximity
                current_building = self.config.get_building(current_room)
                other_building = self.config.get_building(other_room)
                
                if (current_building in ["Roman", "Beach"] and 
                    other_building not in ["Roman", "Beach"]) or \
                   (current_building not in ["Roman", "Beach"] and 
                    other_building in ["Roman", "Beach"]):
                    # One in Roman/Beach, other not
                    fitness -= 0.4
            
            elif time_diff == 2:
                # 1 hour apart
                fitness += 0.25
            
            elif time_diff == 0:
                # Same time slot
                fitness -= 0.25
        
        return fitness
    
    def _get_time_difference(self, time1, time2):
        """Get difference in hours between two times"""
        times = self.config.TIMES
        try:
            idx1 = times.index(time1)
            idx2 = times.index(time2)
            return abs(idx1 - idx2)
        except ValueError:
            return 0
