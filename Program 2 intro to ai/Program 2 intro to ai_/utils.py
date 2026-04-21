"""
Utility module for constraint checking and validation
"""

from config import Config


class ConstraintValidator:
    """Validates and analyzes constraint violations"""
    
    def __init__(self, config):
        self.config = config
    
    def get_room_conflicts(self, schedule):
        """Return list of room conflicts"""
        conflicts = []
        
        for activity1, assignment1 in schedule.items():
            for activity2, assignment2 in schedule.items():
                if activity1 < activity2:  # Avoid duplicates
                    if (assignment1['time'] == assignment2['time'] and 
                        assignment1['room'] == assignment2['room']):
                        conflicts.append((activity1, activity2))
        
        return conflicts
    
    def get_room_violations(self, schedule):
        """Return list of room size violations"""
        violations = []
        
        for activity_name, assignment in schedule.items():
            enrollment = self.config.ACTIVITIES[activity_name]['enrollment']
            room_capacity = self.config.ROOMS[assignment['room']]
            
            if room_capacity < enrollment:
                violations.append({
                    'activity': activity_name,
                    'enrollment': enrollment,
                    'capacity': room_capacity,
                    'type': 'too_small'
                })
            elif room_capacity > enrollment * 3:
                violations.append({
                    'activity': activity_name,
                    'enrollment': enrollment,
                    'capacity': room_capacity,
                    'type': 'too_large_3x'
                })
            elif room_capacity > enrollment * 1.5:
                violations.append({
                    'activity': activity_name,
                    'enrollment': enrollment,
                    'capacity': room_capacity,
                    'type': 'too_large_1.5x'
                })
        
        return violations
    
    def get_facilitator_loads(self, schedule):
        """Return facilitator load analysis"""
        loads = {}
        time_loads = {}
        
        for activity_name, assignment in schedule.items():
            facilitator = assignment['facilitator']
            time = assignment['time']
            
            # Total load
            loads[facilitator] = loads.get(facilitator, 0) + 1
            
            # Load per time slot
            key = (facilitator, time)
            time_loads[key] = time_loads.get(key, 0) + 1
        
        return loads, time_loads
    
    def get_sla_101_status(self, schedule):
        """Check SLA 101 section status"""
        sla101_a = schedule.get("SLA101A")
        sla101_b = schedule.get("SLA101B")
        
        if not (sla101_a and sla101_b):
            return None
        
        time_diff = self._get_time_diff(sla101_a['time'], sla101_b['time'])
        same_room = sla101_a['room'] == sla101_b['room']
        same_time = sla101_a['time'] == sla101_b['time']
        
        return {
            'time_diff': time_diff,
            'same_room': same_room,
            'same_time': same_time,
            'building_a': self.config.get_building(sla101_a['room']),
            'building_b': self.config.get_building(sla101_b['room']),
        }
    
    def get_sla_191_status(self, schedule):
        """Check SLA 191 section status"""
        sla191_a = schedule.get("SLA191A")
        sla191_b = schedule.get("SLA191B")
        
        if not (sla191_a and sla191_b):
            return None
        
        time_diff = self._get_time_diff(sla191_a['time'], sla191_b['time'])
        same_room = sla191_a['room'] == sla191_b['room']
        same_time = sla191_a['time'] == sla191_b['time']
        
        return {
            'time_diff': time_diff,
            'same_room': same_room,
            'same_time': same_time,
            'building_a': self.config.get_building(sla191_a['room']),
            'building_b': self.config.get_building(sla191_b['room']),
        }
    
    def _get_time_diff(self, time1, time2):
        """Get time difference in hours"""
        times = self.config.TIMES
        try:
            idx1 = times.index(time1)
            idx2 = times.index(time2)
            return abs(idx1 - idx2)
        except ValueError:
            return 0


class ScheduleAnalyzer:
    """Analyzes schedule characteristics"""
    
    def __init__(self, config):
        self.config = config
    
    def get_utilization_stats(self, schedule):
        """Get room utilization statistics"""
        room_usage = {}
        
        for activity_name, assignment in schedule.items():
            room = assignment['room']
            enrollment = self.config.ACTIVITIES[activity_name]['enrollment']
            capacity = self.config.ROOMS[room]
            
            if room not in room_usage:
                room_usage[room] = {
                    'capacity': capacity,
                    'total_enrollment': 0,
                    'activities': 0
                }
            
            room_usage[room]['total_enrollment'] += enrollment
            room_usage[room]['activities'] += 1
        
        return room_usage
    
    def get_facilitator_stats(self, schedule):
        """Get facilitator assignment statistics"""
        stats = {}
        
        for facilitator in self.config.FACILITATORS:
            stats[facilitator] = {
                'total_activities': 0,
                'activities': [],
                'preferred_count': 0,
                'other_count': 0,
                'unknown_count': 0
            }
        
        for activity_name, assignment in schedule.items():
            facilitator = assignment['facilitator']
            stats[facilitator]['total_activities'] += 1
            stats[facilitator]['activities'].append(activity_name)
            
            activity_data = self.config.ACTIVITIES[activity_name]
            if facilitator in activity_data['preferred_facilitators']:
                stats[facilitator]['preferred_count'] += 1
            elif facilitator in activity_data['other_facilitators']:
                stats[facilitator]['other_count'] += 1
            else:
                stats[facilitator]['unknown_count'] += 1
        
        return stats
    
    def get_time_distribution(self, schedule):
        """Get distribution of activities across time slots"""
        distribution = {time: 0 for time in self.config.TIMES}
        
        for assignment in schedule.values():
            distribution[assignment['time']] += 1
        
        return distribution
