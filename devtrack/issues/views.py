import json
import os

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Reporter, Issue, CriticalIssue, LowPriorityIssue

ISSUES_FILE = os.path.join(settings.BASE_DIR, 'issues.json')
REPORTERS_FILE = os.path.join(settings.BASE_DIR, 'reporters.json')


def read_file(path):
    # utf-8-sig also accepts files that Windows saved with a hidden BOM
    with open(path, 'r', encoding='utf-8-sig') as f:
        return json.load(f)


def write_file(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)


def next_id(records):
    if len(records) == 0:
        return 1
    return max(record['id'] for record in records) + 1


@csrf_exempt
def reporters(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        all_reporters = read_file(REPORTERS_FILE)

        reporter = Reporter(
            id=next_id(all_reporters),
            name=data.get('name', ''),
            email=data.get('email', ''),
            team=data.get('team', ''),
        )
        try:
            reporter.validate()
        except ValueError as error:
            return JsonResponse({'error': str(error)}, status=400)

        all_reporters.append(reporter.to_dict())
        write_file(REPORTERS_FILE, all_reporters)
        return JsonResponse(reporter.to_dict(), status=201)

    # GET
    all_reporters = read_file(REPORTERS_FILE)
    reporter_id = request.GET.get('id')
    if reporter_id:
        for reporter in all_reporters:
            if reporter['id'] == int(reporter_id):
                return JsonResponse(reporter)
        return JsonResponse({'error': 'Reporter not found'}, status=404)

    return JsonResponse(all_reporters, safe=False)


@csrf_exempt
def issues(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        all_issues = read_file(ISSUES_FILE)
        all_reporters = read_file(REPORTERS_FILE)

        reporter_id = data.get('reporter_id')
        if not any(reporter['id'] == reporter_id for reporter in all_reporters):
            return JsonResponse({'error': 'Reporter not found'}, status=400)

        # Pick the class based on priority. Medium and high use the base Issue class.
        priority = data.get('priority')
        issue_args = {
            'id': next_id(all_issues),
            'title': data.get('title', ''),
            'description': data.get('description', ''),
            'status': data.get('status', ''),
            'priority': priority,
            'reporter_id': reporter_id,
        }
        if priority == 'critical':
            issue = CriticalIssue(**issue_args)
        elif priority == 'low':
            issue = LowPriorityIssue(**issue_args)
        else:
            issue = Issue(**issue_args)

        try:
            issue.validate()
        except ValueError as error:
            return JsonResponse({'error': str(error)}, status=400)

        all_issues.append(issue.to_dict())
        write_file(ISSUES_FILE, all_issues)

        response_data = issue.to_dict()
        response_data['message'] = issue.describe()
        return JsonResponse(response_data, status=201)

    # GET
    all_issues = read_file(ISSUES_FILE)
    issue_id = request.GET.get('id')
    status = request.GET.get('status')

    if issue_id:
        for issue in all_issues:
            if issue['id'] == int(issue_id):
                return JsonResponse(issue)
        return JsonResponse({'error': 'Issue not found'}, status=404)

    if status:
        matching = []
        for issue in all_issues:
            if issue['status'] == status:
                matching.append(issue)
        return JsonResponse(matching, safe=False)

    return JsonResponse(all_issues, safe=False)
