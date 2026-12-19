from django.views.generic import ListView
from .models import Article


class ArticlesListView(ListView):
    model = Article
    template_name = 'blogapp/article_list.html'
    context_object_name = 'article_list'
    paginate_by = 10

    def get_queryset(self):
        return Article.objects.select_related('author', 'category').prefetch_related('tags').defer('content')
