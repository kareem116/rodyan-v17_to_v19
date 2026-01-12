{
    'name': 'HR Service Termination Approval',
    'version': '19.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Add Service Termination Approval group and restrict access to the Approve button in HR Service Termination.',
    'description': """
        This module adds a Service Termination Approval group and restricts the visibility of the Approve button in the HR Service Termination form.
    """,
    'author': 'QS',
    'website': 'http://qs-solutions.com/',
    'license': 'LGPL-3',
    'depends': ['hr', 'odx_service_termination'],
    'data': [
        'security/termination_groups.xml',
        'views/termination_view.xml',
    ],
    'installable': True,
    'application': False,
}