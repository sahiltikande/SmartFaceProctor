from datetime import datetime
from django.utils import timezone

class ExamValidator:
    def __init__(self):
        self.errors = []
        self.warnings = []
    
    def validate_exam_duration(self, duration_minutes):
        """Validate exam duration"""
        try:
            duration = int(duration_minutes)
            if duration < 5:
                self.errors.append("Exam duration must be at least 5 minutes")
                return False
            elif duration > 480:  # 8 hours
                self.errors.append("Exam duration cannot exceed 8 hours")
                return False
            return True
        except ValueError:
            self.errors.append("Invalid exam duration format")
            return False
    
    def validate_exam_date(self, exam_date, exam_time):
        """Validate exam date and time"""
        try:
            date_str = f"{exam_date} {exam_time}"
            exam_datetime_naive = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
            # Make timezone-aware using current timezone
            if timezone.is_naive(exam_datetime_naive):
                current_tz = timezone.get_current_timezone()
                exam_datetime = timezone.make_aware(exam_datetime_naive, current_tz)
            else:
                exam_datetime = exam_datetime_naive
            
            # Check if exam is in the future
            if exam_datetime <= timezone.now():
                self.errors.append("Exam date and time must be in the future")
                return False
                
            return True
        except ValueError:
            self.errors.append("Invalid date or time format")
            return False
    
    def validate_exam_title(self, title):
        """Validate exam title"""
        if not title or not title.strip():
            self.errors.append("Exam title is required")
            return False
        
        if len(title.strip()) < 3:
            self.errors.append("Exam title must be at least 3 characters long")
            return False
            
        if len(title.strip()) > 100:
            self.errors.append("Exam title cannot exceed 100 characters")
            return False
            
        return True
    
    def validate_complete_exam(self, title, exam_date, exam_time, duration_minutes):
        """Validate all exam parameters (without sheet validation)"""
        self.errors = []
        self.warnings = []
        
        # Validate basic fields
        if not self.validate_exam_title(title):
            return False
            
        if not self.validate_exam_date(exam_date, exam_time):
            return False
            
        if not self.validate_exam_duration(duration_minutes):
            return False
        
        return True
    
    def get_validation_summary(self):
        """Get validation summary with errors and warnings"""
        return {
            'is_valid': len(self.errors) == 0,
            'errors': self.errors,
            'warnings': self.warnings,
            'error_count': len(self.errors),
            'warning_count': len(self.warnings)
        }


def validate_exam_data(title, exam_date, exam_time, duration_minutes, sheet_url=None):
    """
    Convenience function to validate exam data.
    The sheet_url parameter is kept for backward compatibility but is ignored.
    """
    validator = ExamValidator()
    is_valid = validator.validate_complete_exam(title, exam_date, exam_time, duration_minutes)
    return validator.get_validation_summary()