import streamlit as st
import requests

API_URL = "http://localhost:8000/diamonds/estimate-price"
# Function to calculate diamond price
def calculate_diamond_price():
    """
    Calls the API to get diamond price estimate
    Returns the estimated price or None if there's an error
    """
    try:
        response = requests.post(API_URL, json=diamond_data)
        response.raise_for_status()  # Raise exception for bad status codes
        result = response.json()
        return result.get('estimated_price')
    except requests.exceptions.ConnectionError:
        st.error("Unable to connect to the API. Please make sure the API server is running on http://localhost:8000")
        return None
    except requests.exceptions.RequestException as e:
        st.error(f"Error calling API: {str(e)}")
        return None
    except Exception as e:
        st.error(f"Unexpected error: {str(e)}")
        return None


# Title of the app
st.title('Diamond Information Collector')

# Form to collect diamond information
with st.form(key='diamond_form'):
    # Input fields
    weight = st.number_input('Weight (in Carat)', min_value=0.0, step=0.01, format="%.2f")
    cut_quality = st.selectbox('Cut Quality', options=['Fair', 'Good', 'Very Good', 'Excellent'])
    color = st.selectbox('Color', options=['D', 'E', 'F', 'G', 'H', 'I', 'J'])
    clarity = st.selectbox('Clarity', options=['FL', 'IF', 'VVS1', 'VVS2', 'VS1', 'VS2', 'SI1', 'SI2', 'I1'])
    length = st.number_input('Length (mm)', min_value=0.0, step=0.01, format="%.2f")
    width = st.number_input('Width (mm)', min_value=0.0, step=0.01, format="%.2f")
    depth_mm = st.number_input('Depth (mm)', min_value=0.0, step=0.01, format="%.2f")

    # Submit button
    submit_button = st.form_submit_button(label='Submit')

# Handle form submission
if submit_button:
    # Validate that all numeric fields are greater than zero
    if weight <= 0:
        st.error("Weight must be greater than zero.")
    elif length <= 0:
        st.error("Length must be greater than zero.")
    elif width <= 0:
        st.error("Width must be greater than zero.")
    elif depth_mm <= 0:
        st.error("Depth must be greater than zero.")
    else:
        diamond_data = {
            'weight': weight,
            'cut_quality': cut_quality,
            'color': color,
            'clarity': clarity,
            'length': length,
            'width': width,
            'depth_mm': depth_mm
        }
        # Calculate and display estimated price
        estimated_price = calculate_diamond_price()
        st.write(f"**Estimated Price:** ${estimated_price:.2f}")
