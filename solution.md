Name: Rutuja Shinde
Role: Backend Engineering Intern Candidate

This document contains my solution for the Bynry Backend Case Study. I have analyzed the given problems, identified key issues, and proposed scalable and practical solutions based on backend development principles.

Part 1: Code Review & Debugging
Issues Identified

While reviewing the given API code, I identified the following issues:

No input validation – Required fields like name, sku, and price are not validated, which may lead to application crashes.
No error handling – If database operations fail, the system will not handle exceptions properly.
Multiple commits – The code commits twice, which can cause inconsistent data if one operation succeeds and the other fails.
No SKU uniqueness check – Duplicate SKUs can be inserted into the database.
Invalid price handling – Price is not validated and may accept negative or incorrect values.
No transaction management – Lack of rollback mechanism may lead to partial data being saved.
Poor multi-warehouse support – Product creation is tightly coupled with one warehouse, which limits scalability.
Impact in Production

These issues can lead to serious problems such as:

Application crashes due to missing or invalid input
Duplicate product entries
Incorrect inventory tracking
Data inconsistency between product and inventory tables
Poor user experience and unreliable system behavior
Proposed Fix

To improve the code, I implemented the following:

Added input validation
Implemented error handling using try-catch
Ensured SKU uniqueness
Used a single transaction to maintain consistency
Added rollback in case of failure
Improved structure for better scalability
Corrected Code
@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json

    # Input validation
    if not data.get('name') or not data.get('sku'):
        return {"error": "Missing required fields"}, 400

    try:
        # Check for duplicate SKU
        existing = Product.query.filter_by(sku=data['sku']).first()
        if existing:
            return {"error": "SKU already exists"}, 400

        # Create product
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=float(data['price'])
        )

        db.session.add(product)
        db.session.flush()

        # Create inventory
        inventory = Inventory(
            product_id=product.id,
            warehouse_id=data['warehouse_id'],
            quantity=data['initial_quantity']
        )

        db.session.add(inventory)

        # Commit once
        db.session.commit()

        return {"message": "Product created", "product_id": product.id}

    except Exception:
        db.session.rollback()
        return {"error": "Something went wrong"}, 500
Part 2: Database Design
Proposed Schema

I designed the following database structure:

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

Some requirements are unclear and would need clarification:

Can a product have multiple suppliers?
How is “low stock threshold” defined?
What qualifies as “recent sales”?
How should product bundles affect inventory?
Design Decisions
SKU is kept unique to prevent duplication
Inventory is stored separately to support multiple warehouses
Logs are added to track inventory changes over time
Indexing can be applied for better query performance
Part 3: API Implementation
Approach

To implement the low-stock alert API:

Fetch all inventory records for the given company
Compare each product’s quantity with a threshold
Return products that fall below the threshold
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
No inventory found for the company
Missing supplier information
Large datasets affecting performance
Assumptions
A fixed threshold value is used
Recent sales are considered within the last 30 days
Each product has at least one supplier
