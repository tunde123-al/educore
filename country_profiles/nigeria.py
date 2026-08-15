PROFILE = {
    'country_code': 'NG',
    'name': 'Nigeria',
    'currency': {'code': 'NGN', 'symbol': '₦', 'decimal_places': 2},
    'education_system': {
        'name': 'WAEC/NECO',
        'academic_calendar': {'term_names': ['First Term', 'Second Term', 'Third Term']},
        'grading_scheme': {
            'scale': [
                {'min': 75, 'grade': 'A1'},
                {'min': 70, 'grade': 'B2'},
                {'min': 65, 'grade': 'B3'},
                {'min': 60, 'grade': 'C4'},
                {'min': 55, 'grade': 'C5'},
                {'min': 50, 'grade': 'C6'},
                {'min': 45, 'grade': 'D7'},
                {'min': 40, 'grade': 'E8'},
                {'min': 0, 'grade': 'F9'}
            ],
            'pass_mark': 40,
            'description': 'A1: 75-100 | B2: 70-74 | B3: 65-69 | C4: 60-64 | C5: 55-59 | C6: 50-54 | D7: 45-49 | E8: 40-44 | F9: 0-39'
        }
    },
    'school_levels': [
        {'name': 'Nursery', 'code': 'NUR', 'order': 1},
        {'name': 'Primary 1', 'code': 'P1', 'order': 2},
        # ...
        {'name': 'JSS 1', 'code': 'JSS1', 'order': 10},
        {'name': 'JSS 2', 'code': 'JSS2', 'order': 11},
        {'name': 'JSS 3', 'code': 'JSS3', 'order': 12},
        {'name': 'SSS 1', 'code': 'SS1', 'order': 13},
        {'name': 'SSS 2', 'code': 'SS2', 'order': 14},
        {'name': 'SSS 3', 'code': 'SS3', 'order': 15},
    ],
    'exam_systems': ['WAEC', 'NECO', 'BECE'],
    'default_subjects': [
        {'name': 'Mathematics', 'code': 'MTH'},
        {'name': 'English Language', 'code': 'ENG'},
        {'name': 'Basic Science', 'code': 'SCI'},
        {'name': 'Social Studies', 'code': 'SST'},
        {'name': 'Computer Studies', 'code': 'CMP'},
        # ... more
    ],
    'payment_providers': ['Paystack', 'Flutterwave'],
    'dashboard_widgets': [
        {'id': 'total_students', 'title': 'Total Students', 'type': 'count'},
        {'id': 'attendance_today', 'title': "Today's Attendance", 'type': 'percentage'},
        {'id': 'revenue', 'title': 'Revenue', 'type': 'currency'},
        {'id': 'outstanding_fees', 'title': 'Outstanding Fees', 'type': 'currency'},
        {'id': 'waec_readiness', 'title': 'WAEC Readiness', 'type': 'progress'},
        {'id': 'neco_readiness', 'title': 'NECO Readiness', 'type': 'progress'},
        {'id': 'common_entrance', 'title': 'Common Entrance Candidates', 'type': 'count'},
        {'id': 'fee_collection', 'title': 'Fee Collection', 'type': 'progress'},
        {'id': 'ai_recommendations', 'title': 'AI Recommendations', 'type': 'list'},
    ],
    'ai_prompts': {
        'report_comment': 'Generate a WAEC-style report comment for a student...',
        'lesson_plan': 'Create a Nigerian lesson plan for...',
        # ...
    },
    'menu_items': [
        {'url': 'dashboard', 'icon': 'home', 'label': 'Dashboard'},
        {'url': 'students:list', 'icon': 'users', 'label': 'Students'},
        {'url': 'academics:index', 'icon': 'book', 'label': 'Academics'},
        {'url': 'finance:index', 'icon': 'money-bill', 'label': 'Finance'},
        {'url': 'waec:index', 'icon': 'certificate', 'label': 'WAEC'},
        {'url': 'ai:index', 'icon': 'robot', 'label': 'AI'},
        {'url': 'reports:index', 'icon': 'chart-line', 'label': 'Reports'},
        {'url': 'automation:index', 'icon': 'cogs', 'label': 'Automation'},
    ],
}