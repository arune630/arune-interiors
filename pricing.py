from pricing import calculate_estimate
def calculate_estimate(property_type, budget):
    base_prices = {
        "2BHK": 400000,
        "3BHK": 600000,
        "Villa": 900000
    }

    base = base_prices.get(property_type, 300000)

    # Adjust based on budget
    if budget > 800000:
        final = base * 1.2
    elif budget < 300000:
        final = base * 0.8
    else:
        final = base

    return int(final)