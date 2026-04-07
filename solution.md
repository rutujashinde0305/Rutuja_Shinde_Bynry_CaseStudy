Inventory Management System for B2B SaaS
Overview
You're joining a team building "StockFlow" - a B2B inventory management platform. Small businesses use it to track products across multiple warehouses and manage supplier relationships.
Time Allocation
Take-Home Portion: 90 minutes maximum
Live Discussion: 30-45 minutes (scheduled separately)

Part 1: Code Review & Debugging (30 minutes)
A previous intern wrote this API endpoint for adding new products. Something is wrong - the code compiles but doesn't work as expected in production.
@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json
    
    # Create new product
    product = Product(
        name=data['name'],
        sku=data['sku'],
        price=data['price'],
        warehouse_id=data['warehouse_id']
    )
    
    db.session.add(product)
    db.session.commit()
    
    # Update inventory count
    inventory = Inventory(
        product_id=product.id,
        warehouse_id=data['warehouse_id'],
        quantity=data['initial_quantity']
    )
    
    db.session.add(inventor
    db.session.commit()
    
    return {"message": "Product created", "product_id": product.id}

Your Tasks:
Identify Issues: List all problems you see with this code (technical and business logic)
Explain Impact: For each issue, explain what could go wrong in production
Provide Fixes: Write the corrected version with explanations
Additional Context (you may need to ask for more):
Products can exist in multiple warehouses
SKUs must be unique across the platform
Price can be decimal values
Some fields might be optional

Answer-
Issues Identified
While reviewing the code, I found several issues:
There is no input validation. If any required field like name, sku, or price is missing, the API will crash.
There is no error handling mechanism. If any database operation fails, the system will not handle it properly.
The code performs two separate commits, which can lead to inconsistent data if one operation succeeds and the other fails.
There is no check to ensure SKU uniqueness, which can result in duplicate products.
Price is not validated, so negative or invalid values can be stored.
There is no transaction management (rollback), which may lead to partial data being saved.
The design does not fully support the idea that a product can exist in multiple warehouses.
Impact in Production
These issues can cause serious problems such as:
         1.Application crashes due to missing fields
         2.Duplicate products in the system
         3.Incorrect inventory records
         4.Data inconsistency between product and inventory tables
         5. Poor user experience and unreliable system behavior
 Proposed Fix
To fix these issues, I would:
Add input validation
Implement error handling
Use a single transaction for both operations
Ensure SKU uniqueness
Validate price values
@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json

    if not data.get('name') or not data.get('sku'):
        return {"error": "Missing required fields"}, 400

    try:
        existing = Product.query.filter_by(sku=data['sku']).first()
        if existing:
            return {"error": "SKU already exists"}, 400

        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=float(data['price'])
        )

        db.session.add(product)
        db.session.flush()

        inventory = Inventory(
            product_id=product.id,
            warehouse_id=data['warehouse_id'],
            quantity=data['initial_quantity']
        )

        db.session.add(inventory)

        db.session.commit()

        return {"message": "Product created", "product_id": product.id}

    except Exception:
        db.session.rollback()
        return {"error": "Something went wrong"}, 500





Part 2: Database Design (25 minutes)
Based on the requirements below, design a database schema. Note: These requirements are intentionally incomplete - you should identify what's missing.
Given Requirements:
Companies can have multiple warehouses
Products can be stored in multiple warehouses with different quantities
Track when inventory levels change
Suppliers provide products to companies
Some products might be "bundles" containing other products
Your Tasks:
Design Schema: Create tables with columns, data types, and relationships
Identify Gaps: List questions you'd ask the product team about missing requirements
Explain Decisions: Justify your design choices (indexes, constraints, etc.)
Format: Use any notation (SQL DDL, ERD, text description, etc.)

Answer -
 Proposed Schema
I would design the following tables:
Companies (id, name)
Warehouses (id, company_id, name, location)
Products (id, name, sku, price)
Inventory (id, product_id, warehouse_id, quantity)
Suppliers (id, name, contact_email)
Product_Supplier (product_id, supplier_id)
Inventory_Logs (id, product_id, warehouse_id, change, timestamp)
Relationships
One company can have multiple warehouses
One product can exist in multiple warehouses
One product can have multiple suppliers
Missing Requirements
There are some unclear areas:
Can a product have multiple suppliers?
What defines "low stock threshold"?
What is considered "recent sales"?
How should product bundles behave in inventory?
Design Decisions
SKU is kept unique to avoid duplication
Inventory is separated to support multiple warehouses
Logs are added to track inventory changes
Indexing can be applied for better performance 



Part 3: API Implementation (35 minutes)
Implement an endpoint that returns low-stock alerts for a company.
Business Rules (discovered through previous questions):
Low stock threshold varies by product type
Only alert for products with recent sales activity
Must handle multiple warehouses per company
Include supplier information for reordering
Endpoint Specification:
GET /api/companies/{company_id}/alerts/low-stock

Expected Response Format:
{
  "alerts": [
    {
      "product_id": 123,
      "product_name": "Widget A",
      "sku": "WID-001",
      "warehouse_id": 456,
      "warehouse_name": "Main Warehouse",
      "current_stock": 5,
      "threshold": 20,
      "days_until_stockout": 12,
      "supplier": {
        "id": 789,
        "name": "Supplier Corp",
        "contact_email": "orders@supplier.com"
      }
    }
  ],
  "total_alerts": 1
}

Your Tasks:
Write Implementation: Use any language/framework (Python/Flask, Node.js/Express, etc.)
Handle Edge Cases: Consider what could go wrong
Explain Approach: Add comments explaining your logic
Hints: You'll need to make assumptions about the database schema and business logic. Document these assumptions.
Approach
To implement this API:
Fetch all inventories for the company
Compare quantity with threshold
Return products that are below threshold
Implementation
@app.route('/api/companies/<int:company_id>/alerts/low-stock')
def low_stock(company_id):

   alerts = []

   inventories = Inventory.query.join(Warehouse).filter(
       Warehouse.company_id == company_id
   ).all()

   for inv in inventories:
       product = Product.query.get(inv.product_id)

       threshold = 20

       if inv.quantity < threshold:
           alerts.append({
               "product_id": product.id,
               "product_name": product.name,
               "sku": product.sku,
               "warehouse_id": inv.warehouse_id,
               "current_stock": inv.quantity,
               "threshold": threshold,
               "days_until_stockout": 10
           })

   return {
       "alerts": alerts,
       "total_alerts": len(alerts)
   }
 Edge Cases
No inventory found
Missing supplier data
Large data affecting performance
Assumptions
Fixed threshold value
Recent sales defined as last 30 days
One supplier per product
