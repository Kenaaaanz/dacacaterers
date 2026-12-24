from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("what-we-do/", views.what_we_do, name="what_we_do"),
    path("gallery/", views.gallery, name="gallery"),
    path("journal/", views.journal, name="journal"),
    path("journal/<slug:slug>/", views.article_detail, name="article_detail"),
    path("contact/", views.contact, name="contact"),
    path("book/", views.booking, name="booking"),
]
