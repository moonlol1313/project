import json
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from .forms import ArticleForm
from .models import Article


def serialize_article(article):
    return {
        "id": article.id,
        "title": article.title,
        "content": article.content,
        "created_at": article.created_at.isoformat(),
    }


def index(request):
    return redirect("article_list")


def article_list(request):
    articles = Article.objects.all()
    return render(request, "articles/list.html", {"articles": articles})


def article_create(request):
    if request.method == "POST":
        form = ArticleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("article_list")
    else:
        form = ArticleForm()
    return render(
        request,
        "articles/form.html",
        {
            "form": form,
            "page_title": "Создание статьи",
            "submit_text": "Сохранить",
        },
    )


def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            return redirect("article_list")
    else:
        form = ArticleForm(instance=article)
    return render(
        request,
        "articles/form.html",
        {
            "form": form,
            "page_title": "Редактирование статьи",
            "submit_text": "Обновить",
        },
    )


@csrf_exempt
def api_articles(request):
    if request.method == "GET":
        data = [serialize_article(item) for item in Article.objects.all()]
        return JsonResponse(data, safe=False, json_dumps_params={"ensure_ascii": False})

    if request.method == "POST":
        try:
            payload = json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return JsonResponse({"error": "Некорректный JSON"}, status=400, json_dumps_params={"ensure_ascii": False})

        title = str(payload.get("title", "")).strip()
        content = str(payload.get("content", "")).strip()
        if not title or not content:
            return JsonResponse(
                {"error": "Поля title и content обязательны"},
                status=400,
                json_dumps_params={"ensure_ascii": False},
            )

        article = Article.objects.create(title=title, content=content)
        return JsonResponse(
            serialize_article(article),
            status=201,
            json_dumps_params={"ensure_ascii": False},
        )

    return JsonResponse({"error": "Метод не поддерживается"}, status=405, json_dumps_params={"ensure_ascii": False})


@csrf_exempt
def api_article_detail(request, pk):
    try:
        article = Article.objects.get(pk=pk)
    except Article.DoesNotExist:
        return JsonResponse({"error": "Статья не найдена"}, status=404, json_dumps_params={"ensure_ascii": False})

    if request.method == "GET":
        return JsonResponse(serialize_article(article), json_dumps_params={"ensure_ascii": False})

    if request.method in ("PUT", "PATCH"):
        try:
            payload = json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return JsonResponse({"error": "Некорректный JSON"}, status=400, json_dumps_params={"ensure_ascii": False})

        title = str(payload.get("title", article.title)).strip()
        content = str(payload.get("content", article.content)).strip()
        if not title or not content:
            return JsonResponse(
                {"error": "Поля title и content не могут быть пустыми"},
                status=400,
                json_dumps_params={"ensure_ascii": False},
            )

        article.title = title
        article.content = content
        article.save()
        return JsonResponse(serialize_article(article), json_dumps_params={"ensure_ascii": False})

    if request.method == "DELETE":
        article.delete()
        return JsonResponse({"status": "deleted", "id": pk}, json_dumps_params={"ensure_ascii": False})

    return JsonResponse({"error": "Метод не поддерживается"}, status=405, json_dumps_params={"ensure_ascii": False})
