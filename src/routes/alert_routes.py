"""
Alert routes for Flask API.

Provides endpoints for Alert domain:
- GET /api/alert - Get all alert documents
- GET /api/alert/<id> - Get a specific alert document by ID
"""
from flask import Blueprint, jsonify, request
from api_utils.flask_utils.token import create_flask_token
from api_utils.flask_utils.breadcrumb import create_flask_breadcrumb
from api_utils.flask_utils.route_wrapper import handle_route_exceptions
from src.services.alert_service import AlertService

import logging
logger = logging.getLogger(__name__)


def create_alert_routes():
    """
    Create a Flask Blueprint exposing alert endpoints.
    
    Returns:
        Blueprint: Flask Blueprint with alert routes
    """
    alert_routes = Blueprint('alert_routes', __name__)
    
    @alert_routes.route('', methods=['GET'])
    @handle_route_exceptions
    def get_alerts():
        """
        GET /api/alert - Retrieve infinite scroll batch of sorted, filtered alert documents.
        
        Query Parameters:
            name: Optional name filter
            after_id: Cursor for infinite scroll (ID of last item from previous batch, omit for first request)
            limit: Items per batch (default: 10, max: 100)
            sort_by: Field to sort by (default: 'name')
            order: Sort order 'asc' or 'desc' (default: 'asc')
        
        Returns:
            JSON response with infinite scroll results: {
                'items': [...],
                'limit': int,
                'has_more': bool,
                'next_cursor': str|None
            }
        
        Raises:
            400 Bad Request: If invalid parameters provided
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        # Get query parameters
        name = request.args.get('name')
        after_id = request.args.get('after_id')
        limit = request.args.get('limit', 10, type=int)
        sort_by = request.args.get('sort_by', 'name')
        order = request.args.get('order', 'asc')
        
        # Service layer validates parameters and raises HTTPBadRequest if invalid
        # @handle_route_exceptions decorator will catch and format the exception
        result = AlertService.get_alerts(
            token, 
            breadcrumb, 
            name=name,
            after_id=after_id,
            limit=limit,
            sort_by=sort_by,
            order=order
        )
        
        logger.info(f"get_alerts Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(result), 200
    
    @alert_routes.route('/<alert_id>', methods=['GET'])
    @handle_route_exceptions
    def get_alert(alert_id):
        """
        GET /api/alert/<id> - Retrieve a specific alert document by ID.
        
        Args:
            alert_id: The alert ID to retrieve
            
        Returns:
            JSON response with the alert document
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        alert = AlertService.get_alert(alert_id, token, breadcrumb)
        logger.info(f"get_alert Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(alert), 200
    
    logger.info("Alert Flask Routes Registered")
    return alert_routes