from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from .models import Choice, Course, Enrollment, Submission


def course_detail(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    return render(
        request,
        "onlinecourse/course_details_bootstrap.html",
        {"course": course},
    )


def extract_answers(request):
    submitted_answers = []
    for key in request.POST:
        if key.startswith("choice"):
            for value in request.POST.getlist(key):
                submitted_answers.append(int(value))
    return submitted_answers


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
    if enrollment is None:
        enrollment = Enrollment.objects.create(user=request.user, course=course)

    submission = Submission.objects.create(enrollment=enrollment)
    selected_ids = extract_answers(request)
    choices = Choice.objects.filter(id__in=selected_ids)
    submission.choices.set(choices)
    submission.save()

    return redirect(
        reverse("onlinecourse:show_exam_result", args=(course.id, submission.id))
    )


def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    selected_ids = list(submission.choices.values_list("id", flat=True))

    total_score = 0
    max_score = 0
    for question in course.question_set.all():
        max_score += question.grade
        if question.is_get_score(selected_ids):
            total_score += question.grade

    score_percent = int((total_score / max_score) * 100) if max_score > 0 else 0
    passed = score_percent >= 70

    context = {
        "course": course,
        "submission": submission,
        "selected_ids": selected_ids,
        "grade": score_percent,
        "total_score": total_score,
        "max_score": max_score,
        "passed": passed,
    }
    return render(request, "onlinecourse/exam_result_bootstrap.html", context)
