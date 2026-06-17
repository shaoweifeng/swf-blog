from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import UserProfile, Diary, DiaryImage, Tag, Like, Favorite

def send(request):
    return render(request,"send.html")

def home(request):
    return render(request,"home.html")

def firstsight(request):
    return render(request,"firstsight.html")

def conflict(request):
    return render(request,"conflict.html")

def movement(request):
    return render(request,"movement.html")

def graduation(request):
    return render(request,"graduation.html")

# 用户注册
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        
        if password != password2:
            messages.error(request, '两次输入的密码不一致')
            return render(request, 'register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, '用户名已存在')
            return render(request, 'register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, '邮箱已被注册')
            return render(request, 'register.html')
        
        user = User.objects.create_user(username=username, email=email, password=password)
        UserProfile.objects.create(user=user, phone=phone)
        login(request, user)
        return redirect('home')
    
    return render(request, 'register.html')

# 用户登录
def user_login(request):
    if request.method == 'POST':
        login_input = request.POST.get('login_input')
        password = request.POST.get('password')
        
        try:
            if '@' in login_input:
                user = User.objects.get(email=login_input)
                username = user.username
            else:
                profile = UserProfile.objects.get(phone=login_input)
                username = profile.user.username
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                return redirect('home')
            else:
                messages.error(request, '账号或密码错误')
                
        except (User.DoesNotExist, UserProfile.DoesNotExist):
            messages.error(request, '账号不存在')
        
        return render(request, 'login.html')
    
    return render(request, 'login.html')

# 用户注销
def user_logout(request):
    logout(request)
    return redirect('login')

# 个人中心
@login_required
def user_profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        # 更新个性签名
        bio = request.POST.get('bio')
        if bio is not None:
            profile.bio = bio
            profile.save()
        
        # 更新头像
        avatar = request.FILES.get('avatar')
        if avatar:
            profile.avatar = avatar
            profile.save()
        
        messages.success(request, '资料更新成功')
        return redirect('user_profile')
    
    # 获取用户的日记
    diaries = Diary.objects.filter(user=request.user).order_by('-created_at')
    
    # 获取用户点赞的日记
    liked_diaries = Like.objects.filter(user=request.user).values_list('diary_id', flat=True)
    
    # 获取用户收藏的日记
    favorite_diaries = Favorite.objects.filter(user=request.user).values_list('diary_id', flat=True)
    
    context = {
        'profile': profile,
        'diaries': diaries,
        'liked_diaries': liked_diaries,
        'favorite_diaries': favorite_diaries,
    }
    return render(request, 'user.html', context)

# 写日记
@login_required
def create_diary(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        category_id = request.POST.get('category')
        is_public = request.POST.get('is_public') == 'on'
        
        if not title or not content:
            messages.error(request, '标题和内容不能为空')
            return redirect('create_diary')
        
        # 创建日记
        diary = Diary.objects.create(
            user=request.user,
            title=title,
            content=content,
            is_public=is_public
        )
        
        # 关联分类
        if category_id:
            try:
                category = Tag.objects.get(id=category_id)
                diary.category_number = category
                diary.save()
            except Tag.DoesNotExist:
                pass
        
        # 处理图片上传
        images = request.FILES.getlist('images')
        for i, image in enumerate(images):
            DiaryImage.objects.create(
                diary=diary,
                image=image,
                order=i
            )
        
        messages.success(request, '日记发布成功')
        return redirect('user_profile')
    
    # 获取所有标签
    tags = Tag.objects.all()
    return render(request, 'create_diary.html', {'tags': tags})

# 日记详情
def diary_detail(request, diary_id):
    diary = get_object_or_404(Diary, id=diary_id)
    images = diary.images.all()
    
    # 检查当前用户是否点赞/收藏
    is_liked = False
    is_favorited = False
    if request.user.is_authenticated:
        is_liked = Like.objects.filter(user=request.user, diary=diary).exists()
        is_favorited = Favorite.objects.filter(user=request.user, diary=diary).exists()
    
    context = {
        'diary': diary,
        'images': images,
        'is_liked': is_liked,
        'is_favorited': is_favorited,
    }
    return render(request, 'diary_detail.html', context)

# 点赞
@login_required
def like_diary(request, diary_id):
    diary = get_object_or_404(Diary, id=diary_id)
    like, created = Like.objects.get_or_create(user=request.user, diary=diary)
    
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.http import JsonResponse
        return JsonResponse({'liked': liked, 'count': diary.likes.count()})
    
    return redirect('diary_detail', diary_id=diary_id)

# 收藏
@login_required
def favorite_diary(request, diary_id):
    diary = get_object_or_404(Diary, id=diary_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, diary=diary)
    
    if not created:
        favorite.delete()
        favorited = False
    else:
        favorited = True
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.http import JsonResponse
        return JsonResponse({'favorited': favorited, 'count': diary.favorites.count()})
    
    return redirect('diary_detail', diary_id=diary_id)

# 删除日记
@login_required
def delete_diary(request, diary_id):
    diary = get_object_or_404(Diary, id=diary_id, user=request.user)
    diary.delete()
    messages.success(request, '日记已删除')
    return redirect('user_profile')


# Create your views here.
