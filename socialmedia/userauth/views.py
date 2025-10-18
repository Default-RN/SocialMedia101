import json
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .models import Followers, LikePost, Post, Profile
from django.db.models import Q
from django.contrib.auth.decorators import login_required
import random
import time
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt



# Signup view
def signup(request):
    if request.method == 'POST':
        fnm = request.POST.get('fnm')
        emailid = request.POST.get('emailid')
        pwd = request.POST.get('pwd')

        try:
            my_user = User.objects.create_user(fnm, emailid, pwd)
            my_user.save()

            # Create profile
            Profile.objects.create(user=my_user, id_user=my_user.id)

            login(request, my_user)
            return redirect('/')
        except:
            invalid = "User already exists"
            return render(request, 'signup.html', {'invalid': invalid})

    return render(request, 'signup.html')


# Login view
def login_view(request):
    if request.method == 'POST':
        fnm = request.POST.get('fnm')
        pwd = request.POST.get('pwd')
        user = authenticate(request, username=fnm, password=pwd)

        if user is not None:
            login(request, user)
            return redirect('/')
        else:
            invalid = "Invalid Credentials"
            return render(request, 'loginn.html', {'invalid': invalid})

    return render(request, 'loginn.html')


# Logout view
@login_required(login_url='/loginn')
def logout_view(request):
    logout(request)
    return redirect('/loginn')


# Home view
@login_required(login_url='/loginn')
def home(request):
    following_users = Followers.objects.filter(follower=request.user.username).values_list('user', flat=True)
    posts = Post.objects.filter(Q(user=request.user.username) | Q(user__in=following_users)).order_by('-created_at')
    profile = Profile.objects.get(user=request.user)

    context = {
        'following_users': following_users,
        'post': posts,
        'profile': profile
    }
    return render(request, 'main.html', context)


# Upload view
@login_required(login_url='/loginn')
def upload(request):
    if request.method == 'POST':
        user = request.user.username
        image = request.FILES.get('image_upload')
        caption = request.POST.get('caption', '')

        Post.objects.create(user=user, image=image, caption=caption)
        return redirect('/')
    return redirect('/')


# Likes view
@login_required(login_url='/loginn')
def likes(request, id):
    if request.method == 'GET':
        username = request.user.username
        post = get_object_or_404(Post, id=id)
        like_filter = LikePost.objects.filter(post_id=id, username=username).first()

        if not like_filter:
            LikePost.objects.create(post_id=id, username=username)
            post.no_of_likes += 1
        else:
            like_filter.delete()
            post.no_of_likes -= 1

        post.save()
        return redirect('/#' + str(id))


# Explore view
@login_required(login_url='/loginn')
def explore(request):
    posts = Post.objects.all().order_by('-created_at')
    profile = Profile.objects.get(user=request.user)
    context = {
        'post': posts,
        'profile': profile
    }
    return render(request, 'explore.html', context)


# Profile view
@login_required(login_url='/loginn')
def profile(request, username):
    user_object = User.objects.get(username=username)
    profile_obj = Profile.objects.get(user=user_object)
    user_profile = get_object_or_404(Profile, user=user_object)

    user_posts = Post.objects.filter(user=username)
    user_post_length = user_posts.count()

    # Follow / Unfollow logic
    follower = request.user.username
    follow_unfollow = 'Unfollow' if Followers.objects.filter(follower=follower, user=username).exists() else 'Follow'

    user_follower_count = Followers.objects.filter(user=username).count()
    user_following_count = Followers.objects.filter(follower=username).count()

    # Handle profile update if it's own profile
    if request.user.username == username and request.method == 'POST':
        bio = request.POST.get('bio', '')
        location = request.POST.get('location', '')

        # Update profile image if uploaded
        if request.FILES.get('image'):
            user_profile.profileimg = request.FILES.get('image')

        user_profile.bio = bio
        user_profile.location = location
        user_profile.save()

        return redirect('/profile/' + username)

    context = {
        'user_object': user_object,
        'profile': profile_obj,
        'user_posts': user_posts,
        'user_post_length': user_post_length,
        'user_profile': user_profile,
        'follow_unfollow': follow_unfollow,
        'user_followers': user_follower_count,
        'user_following': user_following_count,
    }

    return render(request, 'profile.html', context)


# Delete post view
@login_required(login_url='/loginn')
def delete(request, id):
    post = Post.objects.get(id=id)
    post.delete()
    return redirect('/profile/' + request.user.username)


# Search results view
@login_required(login_url='/loginn')
def search_results(request):
    query = request.GET.get('q', '').strip()
    query = query.lstrip('@')

    if query:
        user_results = Profile.objects.filter(user__username__icontains=query)
        post_results = Post.objects.filter(caption__icontains=query)
    else:
        user_results = Profile.objects.none()
        post_results = Post.objects.none()

    context = {
        'query': query,
        'user_results': user_results,
        'post_results': post_results,
    }
    return render(request, 'search_user.html', context)


# View a single post
def home_post(request, id):
    post = Post.objects.get(id=id)
    profile = Profile.objects.get(user=request.user)
    context = {
        'post': post,
        'profile': profile,
    }
    return render(request, 'main.html', context)


# Follow / Unfollow
@login_required(login_url='/loginn')
def follow(request, username):
    follower = request.user
    user_to_follow = get_object_or_404(User, username=username)

    existing = Followers.objects.filter(follower=follower, user=user_to_follow).first()
    if existing:
        existing.delete()
    else:
        Followers.objects.create(follower=follower, user=user_to_follow)

    return redirect('profile', username=username)