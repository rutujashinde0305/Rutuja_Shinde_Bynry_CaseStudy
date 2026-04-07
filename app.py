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
