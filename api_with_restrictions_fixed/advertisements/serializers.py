from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Advertisement, AdvertisementStatusChoices


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name')


class AdvertisementSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator', 'status', 'created_at')

    def create(self, validated_data):
        validated_data['creator'] = self.context['request'].user
        return super().create(validated_data)

    def validate(self, data):
        request = self.context['request']
        user = request.user

        status = data.get('status')
        if status is None and self.instance is not None:
            status = self.instance.status

        if status == AdvertisementStatusChoices.CLOSED:
            return data

        open_ads_qs = Advertisement.objects.filter(
            creator=user,
            status=AdvertisementStatusChoices.OPEN,
        )

        if self.instance is not None:
            open_ads_qs = open_ads_qs.exclude(pk=self.instance.pk)

        if open_ads_qs.count() >= 10:
            raise serializers.ValidationError(
                'У пользователя не может быть больше 10 открытых объявлений.'
            )

        return data
