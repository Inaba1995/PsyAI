from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.contrib import messages

from .models import ImageAnalysis
from .image_analyzer import analyze_image


class AnalyzeView(LoginRequiredMixin, View):
    template_name = "analysis/analyze.html"

    def get(self, request):
        recent = ImageAnalysis.objects.filter(user=request.user)[:10]
        return render(request, self.template_name, {"recent": recent})

    def post(self, request):
        image = request.FILES.get("image")
        if not image:
            messages.error(request, "Please select an image.")
            return redirect("analyze")

        analysis = ImageAnalysis.objects.create(user=request.user, image=image)
        result = analyze_image(analysis.image.path)
        analysis.result = result["result"]
        analysis.confidence = result["confidence"]
        analysis.save()

        return render(request, self.template_name, {
            "analysis": analysis,
            "recent": ImageAnalysis.objects.filter(user=request.user)[:10],
        })
