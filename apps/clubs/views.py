"""Module for views.py in the clubs package."""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Club, Membership, CATEGORY_CHOICES
from .forms import ClubForm
from apps.notifications.utils import create_notification
from django.http import JsonResponse

# Helper decorator for club leader check
def club_leader_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        try:
            profile = request.user.profile
        except:
            from apps.users.views import get_or_create_profile
            profile = get_or_create_profile(request.user)
            
        if not profile.is_club_leader and not request.user.is_staff:
            messages.error(request, 'Access denied. You must be a club leader.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
        """Wrapped view."""
    return _wrapped_view
    """Club leader required."""

def club_list(request):
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    
    clubs = Club.objects.filter(is_active=True)
    
    if query:
        clubs = clubs.filter(Q(name__icontains=query) | Q(description__icontains=query))
    
    if category and category != 'All':
        clubs = clubs.filter(category=category)
        
    paginator = Paginator(clubs, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'categories': [c[0] for c in CATEGORY_CHOICES],
        'selected_category': category,
        'query': query,
    }
    return render(request, 'clubs/club_list.html', context)
    """Club list."""

def club_detail(request, slug):
    club = get_object_or_404(Club, slug=slug, is_active=True)
    membership = None
    if request.user.is_authenticated:
        membership = Membership.objects.filter(student=request.user, club=club).first()
        
    # Get approved members for avatars
    approved_memberships = club.memberships.filter(status='approved').select_related('student__profile')
    
    context = {
        'club': club,
        'membership': membership,
        'approved_memberships': approved_memberships,
    }
    return render(request, 'clubs/club_detail.html', context)
    """Club detail."""

@login_required
def club_join(request, slug):
    if request.user.is_staff:
        messages.error(request, 'Administrators cannot join clubs.')
        return redirect('club_detail', slug=slug)
        
    club = get_object_or_404(Club, slug=slug)
    
    # Check if student is already a member
    if Membership.objects.filter(student=request.user, club=club).exists():
        messages.warning(request, 'You have already requested to join or are a member of this club.')
        return redirect('club_detail', slug=slug)
        
    # Check if club is active
    if not club.is_active:
        messages.error(request, 'This club is currently inactive.')
        return redirect('club_list')
        
    # Check if club is full
    if club.member_count() >= club.max_members:
        messages.error(request, 'This club has reached its maximum member limit.')
        return redirect('club_detail', slug=slug)
        
    # Create pending membership
    Membership.objects.create(student=request.user, club=club, status='pending')
    
    # Notify club leader
    if club.leader:
        create_notification(club.leader, 'New Join Request', 
                           f'{request.user.profile.full_name} wants to join {club.name}.', 'approval')
    
    messages.success(request, f'Your request to join {club.name} has been sent!')
    return redirect('club_detail', slug=slug)
    """Club join."""

@login_required
def club_leave(request, slug):
    club = get_object_or_404(Club, slug=slug)
    Membership.objects.filter(student=request.user, club=club).delete()
    messages.success(request, f'You have left {club.name}.')
    return redirect('club_detail', slug=slug)
    """Club leave."""

def club_search_api(request):
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    
    clubs = Club.objects.filter(is_active=True)
    if query:
        clubs = clubs.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category and category != 'All':
        clubs = clubs.filter(category=category)
        
    data = []
    for club in clubs[:10]: # Limit to 10 for quick search
        data.append({
            'name': club.name,
            'slug': club.slug,
            'category': club.category,
            'short_description': club.short_description,
            'logo_url': club.logo.url if club.logo else None,
            'member_count': club.member_count()
        })
    return JsonResponse({'results': data})
    """Club search api."""

@login_required 
def approve_member(request, pk): 
    if not request.user.profile.is_club_leader and not request.user.is_staff: 
        return redirect('/dashboard/') 
    membership = get_object_or_404(Membership, pk=pk) 
    # Security: leader can only approve members of THEIR club 
    if request.user.profile.is_club_leader and not request.user.is_staff: 
        leader_club = Club.objects.filter(leader=request.user).first() 
        if not leader_club or membership.club != leader_club: 
            messages.error(request, 'You can only approve members of your own club.') 
            return redirect('/leader/members/') 
    membership.status = 'approved' 
    membership.save() 
    try: 
        student_name = membership.student.profile.full_name 
    except: 
        student_name = membership.student.email 
    from apps.notifications.utils import create_notification 
    create_notification( 
        membership.student, 
        'Membership Approved', 
        f'Welcome! Your request to join {membership.club.name} has been approved. You can now access club events and announcements.', 
        'approval' 
    ) 
    messages.success(request, f'{student_name} has been approved.') 
    return redirect(request.META.get('HTTP_REFERER', '/leader/members/')) 
    """Approve member."""

@login_required
def reject_member(request, pk):
    if not request.user.profile.is_club_leader and not request.user.is_staff: 
        return redirect('/dashboard/') 
    membership = get_object_or_404(Membership, pk=pk) 
    # Security: leader can only reject members of THEIR club 
    if request.user.profile.is_club_leader and not request.user.is_staff: 
        leader_club = Club.objects.filter(leader=request.user).first() 
        if not leader_club or membership.club != leader_club: 
            messages.error(request, 'You can only reject members of your own club.') 
            return redirect('/leader/members/')

    membership.status = 'rejected'
    membership.save()
    from apps.notifications.utils import create_notification
    create_notification(membership.student, 'Membership Update',
        f'Your request to join {membership.club.name} was not approved.', 'approval')
        
    try:
        student_name = membership.student.profile.full_name
    except:
        student_name = membership.student.email
        
    messages.info(request, f'Rejected request from {student_name}.')
    return redirect(request.META.get('HTTP_REFERER', '/leader/members/'))
    """Reject member."""

@club_leader_required
def manage_members(request):
    club = get_object_or_404(Club, leader=request.user)
    memberships = club.memberships.all().order_by('-joined_at')
    
    query = request.GET.get('q', '')
    if query:
        memberships = memberships.filter(
            Q(student__profile__full_name__icontains=query) | 
            Q(student__profile__student_id__icontains=query)
        )
        
    return render(request, 'dashboard/manage_members.html', {
        'club': club,
        'memberships': memberships,
        'query': query
    })
    """Manage members."""

@club_leader_required
def edit_club(request):
    club = get_object_or_404(Club, leader=request.user)
    if request.method == 'POST':
        form = ClubForm(request.POST, request.FILES, instance=club)
        if form.is_valid():
            form.save()
            messages.success(request, f'{club.name} information updated successfully!')
            return redirect('club_detail', slug=club.slug)
    else:
        form = ClubForm(instance=club)
    
    return render(request, 'dashboard/edit_club.html', {
        'form': form,
        'club': club
    })
    """Edit club."""

@club_leader_required
def remove_member(request, pk):
    membership = get_object_or_404(Membership, pk=pk)
    if membership.club.leader != request.user:
        messages.error(request, "You are not the leader of this club.")
        return redirect('dashboard')
        
    try:
        student_name = membership.student.profile.full_name
    except:
        student_name = membership.student.email
        
    club_name = membership.club.name
    membership.delete()
    
    create_notification(membership.student, 'Membership Terminated',
        f'You have been removed from {club_name}.', 'system')
        
    messages.success(request, f'Removed {student_name} from {club_name}.')
    return redirect('manage_members')
    """Remove member."""
