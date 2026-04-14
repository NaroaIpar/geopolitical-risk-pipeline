# utils.py

def clip_and_round(value):
    """
    Ensures a value is bounded between 0.00 and 1.00, 
    and rounded to two decimal places.
    """
    # max(0.0, ...) prevents the number from going below 0
    # min(1.0, ...) prevents the number from going above 1
    clipped_value = max(0.0, min(1.0, value))
    
    return round(clipped_value, 2)