# rooms/serializers.py
from rest_framework import serializers
from .models import RoomType, Room, RoomImage

class RoomImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = RoomImage
        fields = ('id', 'image', 'image_url', 'is_primary', 'order')
    
    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image:
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None

class RoomTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = ('id', 'name', 'description', 'capacity', 'base_price', 'amenities')

class RoomListSerializer(serializers.ModelSerializer):
    """Lightweight — used in catalog/availability list."""
    room_type = RoomTypeSerializer(read_only=True)
    primary_image = serializers.SerializerMethodField()
    images = RoomImageSerializer(many=True, read_only=True)  # ADD THIS LINE

    class Meta:
        model = Room
        fields = ('id', 'room_number', 'room_type', 'floor', 'status', 'primary_image', 'images')  # ADD 'images' here

    def get_primary_image(self, obj):
        """Get the primary image URL or first available image"""
        request = self.context.get('request')
        
        # Try to get primary image first
        primary = obj.images.filter(is_primary=True).first()
        if primary:
            if request:
                return request.build_absolute_uri(primary.image.url)
            return primary.image.url
        
        # If no primary, get the first image
        first = obj.images.first()
        if first:
            if request:
                return request.build_absolute_uri(first.image.url)
            return first.image.url
        
        return None

class RoomDetailSerializer(serializers.ModelSerializer):
    """Full detail — includes all images and room type info."""
    room_type = RoomTypeSerializer(read_only=True)
    images = RoomImageSerializer(many=True, read_only=True)

    class Meta:
        model = Room
        fields = ('id', 'room_number', 'room_type', 'floor', 'status', 'images')

class RoomWriteSerializer(serializers.ModelSerializer):
    """Admin create/update."""
    class Meta:
        model = Room
        fields = ('room_number', 'room_type', 'floor', 'status')