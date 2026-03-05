"""
Unit tests for Supplier routes.

These tests validate the Flask route layer for the Supplier domain, using the
generated blueprint factory and mocking out the underlying service and
token/breadcrumb helpers from api_utils.
"""
import unittest
from unittest.mock import patch
from flask import Flask
from src.routes.supplier_routes import create_supplier_routes


class TestSupplierRoutes(unittest.TestCase):
    """Test cases for Supplier routes."""

    def setUp(self):
        """Set up the Flask test client and app context."""
        self.app = Flask(__name__)
        self.app.register_blueprint(
            create_supplier_routes(),
            url_prefix="/api/supplier",
        )
        self.client = self.app.test_client()

        self.mock_token = {"user_id": "test_user", "roles": ["admin"]}
        self.mock_breadcrumb = {"at_time": "sometime", "correlation_id": "correlation_ID"}

    @patch("src.routes.supplier_routes.create_flask_token")
    @patch("src.routes.supplier_routes.create_flask_breadcrumb")
    @patch("src.routes.supplier_routes.SupplierService.create_supplier")
    @patch("src.routes.supplier_routes.SupplierService.get_supplier")
    def test_create_supplier_success(
        self,
        mock_get_supplier,
        mock_create_supplier,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test POST /api/supplier for successful creation."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_create_supplier.return_value = "123"
        mock_get_supplier.return_value = {
            "_id": "123",
            "name": "test-supplier",
            "status": "active",
        }

        response = self.client.post(
            "/api/supplier",
            json={"name": "test-supplier", "status": "active"},
        )

        self.assertEqual(response.status_code, 201)
        data = response.json
        self.assertEqual(data["_id"], "123")
        mock_create_supplier.assert_called_once()
        mock_get_supplier.assert_called_once_with(
            "123", self.mock_token, self.mock_breadcrumb
        )

    @patch("src.routes.supplier_routes.create_flask_token")
    @patch("src.routes.supplier_routes.create_flask_breadcrumb")
    @patch("src.routes.supplier_routes.SupplierService.get_suppliers")
    def test_get_suppliers_no_filter(
        self,
        mock_get_suppliers,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/supplier without name filter."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_suppliers.return_value = {
            "items": [
                {"_id": "123", "name": "supplier1"},
                {"_id": "456", "name": "supplier2"},
            ],
            "limit": 10,
            "has_more": False,
            "next_cursor": None,
        }

        response = self.client.get("/api/supplier")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertIsInstance(data, dict)
        self.assertIn("items", data)
        self.assertEqual(len(data["items"]), 2)
        mock_get_suppliers.assert_called_once_with(
            self.mock_token,
            self.mock_breadcrumb,
            name=None,
            after_id=None,
            limit=10,
            sort_by="name",
            order="asc",
        )

    @patch("src.routes.supplier_routes.create_flask_token")
    @patch("src.routes.supplier_routes.create_flask_breadcrumb")
    @patch("src.routes.supplier_routes.SupplierService.get_suppliers")
    def test_get_suppliers_with_name_filter(
        self,
        mock_get_suppliers,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/supplier with name query parameter."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_suppliers.return_value = {
            "items": [{"_id": "123", "name": "test-supplier"}],
            "limit": 10,
            "has_more": False,
            "next_cursor": None,
        }

        response = self.client.get("/api/supplier?name=test")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertIsInstance(data, dict)
        self.assertIn("items", data)
        self.assertEqual(len(data["items"]), 1)
        mock_get_suppliers.assert_called_once_with(
            self.mock_token,
            self.mock_breadcrumb,
            name="test",
            after_id=None,
            limit=10,
            sort_by="name",
            order="asc",
        )

    @patch("src.routes.supplier_routes.create_flask_token")
    @patch("src.routes.supplier_routes.create_flask_breadcrumb")
    @patch("src.routes.supplier_routes.SupplierService.get_supplier")
    def test_get_supplier_success(
        self,
        mock_get_supplier,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/supplier/<id> for successful response."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_supplier.return_value = {
            "_id": "123",
            "name": "supplier1",
        }

        response = self.client.get("/api/supplier/123")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertEqual(data["_id"], "123")
        mock_get_supplier.assert_called_once_with(
            "123", self.mock_token, self.mock_breadcrumb
        )

    @patch("src.routes.supplier_routes.create_flask_token")
    @patch("src.routes.supplier_routes.create_flask_breadcrumb")
    @patch("src.routes.supplier_routes.SupplierService.get_supplier")
    def test_get_supplier_not_found(
        self,
        mock_get_supplier,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/supplier/<id> when document is not found."""
        from api_utils.flask_utils.exceptions import HTTPNotFound

        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_supplier.side_effect = HTTPNotFound(
            "Supplier 999 not found"
        )

        response = self.client.get("/api/supplier/999")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"], "Supplier 999 not found")

    @patch("src.routes.supplier_routes.create_flask_token")
    def test_create_supplier_unauthorized(self, mock_create_token):
        """Test POST /api/supplier when token is invalid."""
        from api_utils.flask_utils.exceptions import HTTPUnauthorized

        mock_create_token.side_effect = HTTPUnauthorized("Invalid token")

        response = self.client.post(
            "/api/supplier",
            json={"name": "test"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertIn("error", response.json)


if __name__ == "__main__":
    unittest.main()
