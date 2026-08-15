# Education system settings
EDUCATION_SYSTEM = 'UK'  # or 'Canada'

# Academic year format
ACADEMIC_YEAR_FORMAT = 'YYYY-YYYY'  # e.g., 2024-2025

# Grading system
GRADING_SYSTEM = {
    'UK': {
        'grades': ['9', '8', '7', '6', '5', '4', '3', '2', '1'],
        'passing_grade': '4',
        'thresholds': [90, 80, 70, 60, 50, 40, 30, 20, 0]
    },
    'Canada': {
        'grades': ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F'],
        'passing_grade': 'C',
        'thresholds': [90, 85, 80, 77, 73, 70, 67, 63, 60, 50, 0]
    }
}

# Currency settings
CURRENCY_SYMBOLS = {
    'UK': '£',
    'Canada': 'C$'
}

# Term names
TERM_NAMES = {
    'UK': ['Autumn Term', 'Spring Term', 'Summer Term'],
    'Canada': ['Semester 1', 'Semester 2', 'Summer Term']
}