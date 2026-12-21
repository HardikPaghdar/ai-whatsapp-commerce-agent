from common import *

TRAINING = {
    "browse": ["show products catalog browse", "what do you sell recommend something", "list items", "see options"],
    "buy": ["buy order purchase add to cart", "want to order this product", "add two items", "checkout please"],
    "stock": ["is it available in stock", "stock availability", "do you have any left", "inventory check"],
    "status": ["track order where is shipment", "shipping status", "order tracking", "delivery update"]
}
CATALOG = {"Bamboo bottle": {"price":24,"stock":12}, "Canvas tote": {"price":18,"stock":8}, "Desk planter": {"price":32,"stock":0}}

def run(d):
    message = required(d, "message")
    product = choice(d, "product", list(CATALOG))
    quantity = number(d, "quantity", 1, 20)
    intent = classify(message, TRAINING)
    item = CATALOG[product]
    available = quantity <= item["stock"]
    # Classifier may recommend; explicit checkout button authorizes simulated order.
    actions = ["Confirm simulated order"] if available and intent["label"] == "buy" and intent["confidence"] >= .65 else []
    status = "Cart ready" if actions else ("Out of stock / insufficient stock" if not available else "Information only")
    response = ("Your requested quantity is available. Confirm to create a demo order." if actions else
                ("Sorry, requested quantity is unavailable." if not available else "Product information only; no order placed."))
    return result("Conversation & cart", response,
        [["Detected intent",intent["label"]],["Available units",str(item["stock"])],["Cart total",f"${quantity*item['price']:,}" if actions else "—"]],
        [["Customer message",message],["Agent reply",response],["Selected product",product],["Quantity",str(quantity)],["Unit price",f"${item['price']}"],["Catalog"," · ".join(f"{k}: ${v['price']} ({v['stock']} in stock)" for k,v in CATALOG.items())]],
        ["Classify message","Check catalog","Confirm cart"], status, actions, intent,
        product=product, quantity=quantity, total=quantity*item["price"] if actions else 0)

def transition(r, action):
    if action != "Confirm simulated order":
        raise ValueError("Unknown action")
    r["status"] = "Order recorded (simulated)"
    r["summary"] = "Your demo order was recorded. No payment or shipment was initiated."
    r["rows"] = [[label, r["summary"] if label == "Agent reply" else value] for label, value in r["rows"]]
    r["rows"].append(["Order status", "Awaiting fulfillment · no payment or shipment"])
    r["actions"] = []
    return r
