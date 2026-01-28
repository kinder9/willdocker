from .models import (UserProfile, Category, Product, SubCategory, ProductImage, Review, Cart, CartItem)
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate


class UserRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ('first_name', 'username', 'password', 'phone_number',)
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = UserProfile.objects.create_user(**validated_data)
        return user

    def to_representation(self, instance):
        refresh = RefreshToken.for_user(instance)
        return {
            'user': {
                'username': instance.username,
                'email': instance.email,
            },
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(**data)
        if user and user.is_active:
            return user
        raise serializers.ValidationError("Неверные учетные данные")

    def to_representation(self, instance):
        refresh = RefreshToken.for_user(instance)
        return {
            'user': {
                'username': instance.username,
                'email': instance.email,
            },
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }

class UserprofileSerializers(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'

class UserprofileSimpleSerializers(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['first_name']

class CategoryListSerializers(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'category_image', 'category_name']

class SubcategoryListSerializers(serializers.ModelSerializer):
    class Meta:
        model = SubCategory
        fields = ['id', 'subcategory_name']

class SubcategoryNameSerializers(serializers.ModelSerializer):
    class Meta:
        model = SubCategory
        fields = ['subcategory_name']

class CategoryDetailSerializers(serializers.ModelSerializer):
    sub_categories = SubcategoryListSerializers(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['category_name', 'sub_categories']

class ProductImageSerializers(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['image']

class ProductListSerializers(serializers.ModelSerializer):
    product_images = ProductImageSerializers(many=True, read_only=True)
    created_date = serializers.DateField(format='%d-%m-%y')
    get_avg_rating = serializers.SerializerMethodField()
    get_count_people = serializers.SerializerMethodField

    class Meta:
        model = Product
        fields = ['id', 'subcategory', 'product_name', 'price', 'product_type', 'product_images', 'created_date', 'get_avg_rating', 'get_count_people']

    def get_avg_rating(self, obj):
        return obj.get_avg_rating()

    def get_count_people(self, obj):
        return obj.get_count_people()

class SubcategoryDetailSerializers(serializers.ModelSerializer):
    products = ProductListSerializers(many=True, read_only=True)

    class Meta:
        model = SubCategory
        fields = ['subcategory_name', 'products']

class ReviewSerializers(serializers.ModelSerializer):
    created_date = serializers.DateTimeField(format='%d-%m-%y')
    user = UserprofileSimpleSerializers()
    class Meta:
        model = Review
        fields = ['user','commet','stars', 'created_date']

class ProductDetailSerializers(serializers.ModelSerializer):
    product_images = ProductImageSerializers(many=True, read_only=True)
    created_date = serializers.DateField(format='%d-%m-%y')
    subcategory = SubcategoryNameSerializers()
    reviews = ReviewSerializers(many=True,read_only=True)
    class Meta:
        model = Product
        fields = ['product_name', 'subcategory', 'price', 'product_images', 'video',
                  'article_number', 'description', 'product_type','created_date', 'reviews']

class CartItemSerializers(serializers.ModelSerializer):
    product = ProductListSerializers(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), write_only=True,source='product')
    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id','quantity']

class CartSerializers(serializers.ModelSerializer):
    items = CartItemSerializers(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'user', 'items']


