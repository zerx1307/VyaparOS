import os
import requests
import json
from datetime import datetime
import hashlib
import hmac
import base64

class MicroLoanProvider:
    """Base class for micro loan providers"""
    def __init__(self, api_key=None, api_secret=None, base_url=None):
        self.api_key = api_key or os.getenv('LOAN_API_KEY', '')
        self.api_secret = api_secret or os.getenv('LOAN_API_SECRET', '')
        self.base_url = base_url or os.getenv('LOAN_API_URL', '')
        
    def check_eligibility(self, user_data):
        """Check if a user is eligible for a loan"""
        raise NotImplementedError("Subclasses must implement this method")
        
    def apply_for_loan(self, user_data, loan_amount, loan_term):
        """Apply for a loan"""
        raise NotImplementedError("Subclasses must implement this method")
        
    def get_loan_status(self, loan_id):
        """Get the status of a loan application"""
        raise NotImplementedError("Subclasses must implement this method")
        
    def get_loan_offers(self, user_data):
        """Get loan offers available for a user"""
        raise NotImplementedError("Subclasses must implement this method")


class RupeekMicroLoan(MicroLoanProvider):
    """Implementation for Rupeek Fintech loans API"""
    
    def __init__(self, api_key=None, api_secret=None):
        super().__init__(
            api_key=api_key,
            api_secret=api_secret,
            base_url="https://api.rupeek.fintech/v1"
        )
        
    def _generate_signature(self, payload, timestamp):
        """Generate HMAC signature for API authentication"""
        message = f"{timestamp}.{json.dumps(payload)}"
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).digest()
        return base64.b64encode(signature).decode('utf-8')
        
    def _make_request(self, endpoint, method="GET", payload=None):
        """Make authenticated request to API"""
        if not self.api_key or not self.api_secret:
            return {"error": "API credentials not configured", "success": False}
            
        # Mock response for development (no actual API call)
        if os.getenv('ENVIRONMENT') == 'development':
            return self._mock_response(endpoint, method, payload)
        
        url = f"{self.base_url}/{endpoint}"
        timestamp = str(int(datetime.now().timestamp()))
        headers = {
            "Content-Type": "application/json",
            "X-Api-Key": self.api_key,
            "X-Timestamp": timestamp
        }
        
        if payload:
            headers["X-Signature"] = self._generate_signature(payload, timestamp)
            
        try:
            if method == "GET":
                response = requests.get(url, headers=headers)
            elif method == "POST":
                response = requests.post(url, headers=headers, json=payload)
            else:
                return {"error": "Unsupported HTTP method", "success": False}
                
            return response.json()
        except Exception as e:
            return {"error": str(e), "success": False}
    
    def _mock_response(self, endpoint, method, payload):
        """Generate mock responses for development"""
        if endpoint == "eligibility" and method == "POST":
            # Mock eligibility response
            if payload.get("business_vintage_months", 0) < 6:
                return {
                    "success": True,
                    "eligible": False,
                    "reason": "Business too new (less than 6 months old)",
                    "suggested_wait_time": "Wait until your business is at least 6 months old"
                }
            
            avg_monthly_revenue = payload.get("average_monthly_revenue", 0)
            if avg_monthly_revenue < 50000:
                return {
                    "success": True,
                    "eligible": False,
                    "reason": "Monthly revenue too low",
                    "suggested_wait_time": "Improve your monthly revenue to at least ₹50,000"
                }
                
            return {
                "success": True,
                "eligible": True,
                "max_loan_amount": min(avg_monthly_revenue * 3, 500000),
                "interest_rate_range": {
                    "min": 12.0,
                    "max": 18.0
                },
                "available_terms": [3, 6, 12]
            }
            
        elif endpoint == "loan-offers" and method == "POST":
            # Mock loan offers
            if payload.get("business_vintage_months", 0) < 6:
                return {"success": True, "offers": []}
                
            avg_monthly_revenue = payload.get("average_monthly_revenue", 0)
            gst_registered = payload.get("gst_registered", False)
            
            offers = []
            # Basic offer
            offers.append({
                "offer_id": "BASIC2023",
                "name": "Basic Business Loan",
                "max_amount": min(avg_monthly_revenue * 2, 300000),
                "interest_rate": 18.0,
                "terms_months": [3, 6, 12],
                "processing_fee_percent": 2.0,
                "requirements": ["PAN Card", "Bank Statements (6 months)"]
            })
            
            # Better offer for GST registered businesses
            if gst_registered:
                offers.append({
                    "offer_id": "GSTPLUS2023",
                    "name": "GST Advantage Loan",
                    "max_amount": min(avg_monthly_revenue * 3, 500000),
                    "interest_rate": 15.0,
                    "terms_months": [3, 6, 12, 24],
                    "processing_fee_percent": 1.5,
                    "requirements": ["PAN Card", "GST Returns (6 months)", "Bank Statements (3 months)"]
                })
                
            # Premium offer for high-revenue businesses
            if avg_monthly_revenue > 100000:
                offers.append({
                    "offer_id": "PREMIUM2023",
                    "name": "Premium Business Loan",
                    "max_amount": min(avg_monthly_revenue * 4, 1000000),
                    "interest_rate": 13.5,
                    "terms_months": [6, 12, 24, 36],
                    "processing_fee_percent": 1.0,
                    "requirements": ["PAN Card", "GST Returns (12 months)", "Bank Statements (12 months)", "Business Registration Proof"]
                })
                
            return {"success": True, "offers": offers}
            
        elif endpoint == "apply" and method == "POST":
            # Mock loan application
            return {
                "success": True,
                "loan_id": f"LOAN{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "status": "PENDING_DOCUMENTS",
                "required_documents": [
                    {"name": "PAN Card", "status": "PENDING"},
                    {"name": "Bank Statements", "status": "PENDING"},
                    {"name": "Business Proof", "status": "PENDING"}
                ],
                "next_steps": "Please upload all required documents to proceed with your loan application."
            }
            
        elif endpoint.startswith("status/") and method == "GET":
            # Mock loan status check
            loan_id = endpoint.split("/")[1]
            if loan_id:
                return {
                    "success": True,
                    "loan_id": loan_id,
                    "status": "PENDING_APPROVAL",
                    "applied_on": datetime.now().strftime("%Y-%m-%d"),
                    "amount": payload.get("loan_amount", 100000) if payload else 100000,
                    "term_months": payload.get("loan_term", 12) if payload else 12,
                    "interest_rate": 15.0,
                    "emi": 9250,  # Mock EMI calculation
                    "total_payable": 111000,
                    "documents_status": "VERIFICATION_IN_PROGRESS",
                    "estimated_disbursement_date": (datetime.now().replace(day=datetime.now().day + 3)).strftime("%Y-%m-%d") if datetime.now().day <= 28 else (datetime.now().replace(month=datetime.now().month+1, day=3)).strftime("%Y-%m-%d")
                }
                
        return {"error": "Unknown endpoint or method", "success": False}
        
    def check_eligibility(self, user_data):
        """
        Check if a user is eligible for a loan
        
        Args:
            user_data: Dict with business info including:
                - business_name: Name of the business
                - business_vintage_months: How many months the business has been operating
                - average_monthly_revenue: Average monthly revenue in INR
                - gst_registered: Boolean indicating if business is GST registered
                - business_type: Type of business
                - industry: Industry of the business
        """
        return self._make_request("eligibility", method="POST", payload=user_data)
        
    def get_loan_offers(self, user_data):
        """
        Get loan offers available for a user
        
        Args:
            user_data: Dict with business info (same as check_eligibility)
        """
        return self._make_request("loan-offers", method="POST", payload=user_data)
        
    def apply_for_loan(self, user_data, loan_amount, loan_term, offer_id=None):
        """
        Apply for a loan
        
        Args:
            user_data: Dict with business info
            loan_amount: Amount in INR
            loan_term: Term in months
            offer_id: Optional offer ID if applying for a specific offer
        """
        payload = {
            **user_data,
            "loan_amount": loan_amount,
            "loan_term": loan_term
        }
        
        if offer_id:
            payload["offer_id"] = offer_id
            
        return self._make_request("apply", method="POST", payload=payload)
        
    def get_loan_status(self, loan_id):
        """
        Get the status of a loan application
        
        Args:
            loan_id: ID of the loan to check
        """
        return self._make_request(f"status/{loan_id}", method="GET")


class LendingKartLoan(MicroLoanProvider):
    """Implementation for LendingKart loans API"""
    
    def __init__(self, api_key=None, api_secret=None):
        super().__init__(
            api_key=api_key,
            api_secret=api_secret,
            base_url="https://api.lendingkart.com/partners/v2"
        )
    
    # Similar implementations as RupeekMicroLoan with specific differences
    # for the LendingKart API would be implemented here


class MicroLoanManager:
    """Class to manage all micro loan providers"""
    
    def __init__(self):
        self.providers = {
            "rupeek": RupeekMicroLoan(),
            "lendingkart": LendingKartLoan()
        }
        
    def get_all_offers(self, user_data):
        """Get loan offers from all configured providers"""
        all_offers = {}
        
        for provider_name, provider in self.providers.items():
            try:
                response = provider.get_loan_offers(user_data)
                if response.get("success"):
                    all_offers[provider_name] = response.get("offers", [])
                else:
                    all_offers[provider_name] = {"error": response.get("error", "Unknown error")}
            except Exception as e:
                all_offers[provider_name] = {"error": str(e)}
                
        return all_offers
        
    def get_best_offers(self, user_data, amount_needed=None):
        """
        Get the best loan offers from all providers
        
        Args:
            user_data: Dict with business info
            amount_needed: Optional amount needed, to filter offers that are too small
        """
        all_offers = self.get_all_offers(user_data)
        best_offers = []
        
        for provider, offers in all_offers.items():
            if isinstance(offers, list):
                for offer in offers:
                    # Skip if offer amount is less than needed
                    if amount_needed and offer.get("max_amount", 0) < amount_needed:
                        continue
                        
                    best_offers.append({
                        "provider": provider,
                        **offer
                    })
        
        # Sort by interest rate (lowest first)
        best_offers.sort(key=lambda x: x.get("interest_rate", 99.9))
        
        return best_offers
        
    def apply_for_loan(self, provider_name, user_data, loan_amount, loan_term, offer_id=None):
        """Apply for a loan with a specific provider"""
        provider = self.providers.get(provider_name)
        if not provider:
            return {"error": f"Unknown provider: {provider_name}", "success": False}
            
        return provider.apply_for_loan(user_data, loan_amount, loan_term, offer_id)
        
    def check_loan_status(self, provider_name, loan_id):
        """Check status of a loan with a specific provider"""
        provider = self.providers.get(provider_name)
        if not provider:
            return {"error": f"Unknown provider: {provider_name}", "success": False}
            
        return provider.get_loan_status(loan_id)


# Usage example
if __name__ == "__main__":
    # This is just for testing
    loan_manager = MicroLoanManager()
    
    # Example user data
    user_data = {
        "business_name": "Sharma Textiles",
        "business_vintage_months": 24,
        "average_monthly_revenue": 120000,
        "gst_registered": True,
        "business_type": "Manufacturing",
        "industry": "Textiles"
    }
    
    # Get best offers
    best_offers = loan_manager.get_best_offers(user_data, amount_needed=200000)
    print(f"Found {len(best_offers)} suitable offers")
    
    for offer in best_offers:
        print(f"Provider: {offer['provider']}")
        print(f"Offer: {offer['name']}")
        print(f"Max Amount: ₹{offer['max_amount']}")
        print(f"Interest Rate: {offer['interest_rate']}%")
        print(f"Terms: {offer['terms_months']} months")
        print("---")
