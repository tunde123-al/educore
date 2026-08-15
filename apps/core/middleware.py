"""
Multi-tenancy Middleware - Prepare for future multi-school support
"""

from django.utils.deprecation import MiddlewareMixin
from django.http import Http404
from apps.core.models import School


class TenantMiddleware(MiddlewareMixin):
    """
    Middleware to handle multi-tenancy
    """
    
    def process_request(self, request):
        # Skip for admin, static, etc.
        path = request.path
        if path.startswith('/admin/') or path.startswith('/static/') or path.startswith('/media/'):
            return
        
        # Get tenant from request
        tenant = self.get_tenant(request)
        
        if tenant:
            request.tenant = tenant
        else:
            # For now, use default school
            try:
                request.tenant = School.objects.first()
            except:
                request.tenant = None
    
    def get_tenant(self, request):
        """Get tenant from various sources"""
        # From subdomain
        host = request.get_host()
        subdomain = host.split('.')[0] if '.' in host else None
        if subdomain and subdomain not in ['www', 'localhost', '127.0.0.1']:
            try:
                return School.objects.get(subdomain=subdomain)
            except School.DoesNotExist:
                pass
        
        # From header
        tenant_id = request.headers.get('X-Tenant-ID')
        if tenant_id:
            try:
                return School.objects.get(id=tenant_id)
            except School.DoesNotExist:
                pass
        
        # From query parameter
        tenant_id = request.GET.get('tenant_id')
        if tenant_id:
            try:
                return School.objects.get(id=tenant_id)
            except School.DoesNotExist:
                pass
        
        return None


class TenantDatabaseRouter:
    """
    Database router for multi-tenancy
    """
    
    def db_for_read(self, model, **hints):
        """Use tenant-specific database if configured"""
        if hasattr(model, 'school'):
            # Use default database for now
            return 'default'
        return None
    
    def db_for_write(self, model, **hints):
        """Use tenant-specific database if configured"""
        if hasattr(model, 'school'):
            return 'default'
        return None
    
    def allow_relation(self, obj1, obj2, **hints):
        """Allow relations within the same tenant"""
        return True
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """Allow migrations on all databases"""
        return db == 'default'