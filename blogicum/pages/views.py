from django.views.generic import TemplateView


class AboutPageView(TemplateView):
    template_name = 'pages/about.html'


class RulesPageView(TemplateView):
    template_name = 'pages/rules.html'


class Error404View(TemplateView):
    template_name = 'pages/404.html'


class Error403View(TemplateView):
    template_name = 'pages/403csrf.html'


class Error500View(TemplateView):
    template_name = 'pages/500.html'
