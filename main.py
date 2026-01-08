import streamlit as st
import pandas as pd
import numpy as np
import folium
from streamlit_folium import folium_static
from datetime import datetime, timedelta
import time

# Page configuration
st.set_page_config(
    page_title="AI Parking System",
    page_icon="🚗",
    layout="wide"
)

# Initialize session state
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'user_data' not in st.session_state:
    st.session_state.user_data = {}
if 'selected_location' not in st.session_state:
    st.session_state.selected_location = None
if 'booked_slot' not in st.session_state:
    st.session_state.booked_slot = None

# Mock data - Replace with your AI model predictions
parking_locations = [
    {'id': 1, 'name': 'Central Mall Parking', 'lat': 21.1458, 'lng': 79.0882, 'total_slots': 15, 'occupied': 8},
    {'id': 2, 'name': 'City Center Plaza', 'lat': 21.1498, 'lng': 79.0906, 'total_slots': 20, 'occupied': 12},
    {'id': 3, 'name': 'Tech Park Garage', 'lat': 21.1390, 'lng': 79.0950, 'total_slots': 25, 'occupied': 18},
    {'id': 4, 'name': 'Railway Station Parking', 'lat': 21.1520, 'lng': 79.0850, 'total_slots': 30, 'occupied': 22}
]

# Parked and moving cars
parked_cars = [
    {'lat': 21.1460, 'lng': 79.0885},
    {'lat': 21.1400, 'lng': 79.0955},
]

moving_cars = [
    {'lat': 21.1495, 'lng': 79.0910},
    {'lat': 21.1525, 'lng': 79.0855},
]

def calculate_travel_time(user_location, parking_location):
    """
    Calculate travel time between user location and parking spot
    Replace this with your AI model for accurate predictions
    """
    # Mock calculation - integrate with your distance/time prediction model
    lat_diff = abs(user_location[0] - parking_location['lat'])
    lng_diff = abs(user_location[1] - parking_location['lng'])
    distance = np.sqrt(lat_diff**2 + lng_diff**2) * 111  # Rough km conversion
    travel_time = distance * 10  # Mock: 10 mins per km
    return int(travel_time)

def check_slot_reallocation(booked_slots, threshold_minutes=20):
    """
    Check if any booked slot should be reallocated based on travel time
    Integrate with your AI model here
    """
    current_time = datetime.now()
    reallocated = []
    
    for slot in booked_slots:
        booking_time = slot['booking_time']
        estimated_arrival = slot['estimated_arrival']
        travel_time = slot['travel_time_minutes']
        
        time_elapsed = (current_time - booking_time).seconds / 60
        
        # If travel time + buffer exceeds threshold, reallocate
        if time_elapsed > threshold_minutes and travel_time > threshold_minutes:
            reallocated.append(slot)
    
    return reallocated

def create_map(center_lat, center_lng, parking_locations_list, selected_location=None):
    """Create interactive map with parking locations and car status"""
    m = folium.Map(
        location=[center_lat, center_lng],
        zoom_start=13,
        tiles='OpenStreetMap'
    )
    
    # Add parked cars (red pins)
    for car in parked_cars:
        folium.Marker(
            [car['lat'], car['lng']],
            popup='Parked Car',
            icon=folium.Icon(color='red', icon='car', prefix='fa')
        ).add_to(m)
    
    # Add moving cars (blue pins)
    for car in moving_cars:
        folium.Marker(
            [car['lat'], car['lng']],
            popup='Moving Car',
            icon=folium.Icon(color='blue', icon='car', prefix='fa')
        ).add_to(m)
    
    # Add parking locations
    for location in parking_locations_list:
        available = location['total_slots'] - location['occupied']
        color = 'green' if available > 5 else 'orange' if available > 0 else 'red'
        
        popup_html = f"<b>{location['name']}</b><br>Available: {available}/{location['total_slots']}"
        
        folium.Marker(
            [location['lat'], location['lng']],
            popup=popup_html,
            icon=folium.Icon(color=color, icon='info-sign'),
            tooltip=location['name']
        ).add_to(m)
        
        # Highlight selected location
        if selected_location and selected_location['id'] == location['id']:
            folium.Circle(
                [location['lat'], location['lng']],
                radius=200,
                color='blue',
                fill=True,
                opacity=0.3
            ).add_to(m)
    
    return m

# Header
st.title("🚗 AI-Based Smart Parking System")
st.markdown("---")

# Progress bar
progress = st.session_state.step / 4
st.progress(progress)
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Step 1", "User Info", delta="✓" if st.session_state.step > 1 else "")
with col2:
    st.metric("Step 2", "Location", delta="✓" if st.session_state.step > 2 else "")
with col3:
    st.metric("Step 3", "Select Slot", delta="✓" if st.session_state.step > 3 else "")
with col4:
    st.metric("Step 4", "Confirmed", delta="✓" if st.session_state.step > 4 else "")

st.markdown("---")

# STEP 1: User Information
if st.session_state.step == 1:
    st.header("📝 Step 1: Enter Your Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input("👤 Full Name", placeholder="Enter your name")
        phone = st.text_input("📱 Phone Number", placeholder="10-digit number", max_chars=10)
    
    with col2:
        email = st.text_input("📧 Email ID", placeholder="your.email@example.com")
        vehicle_number = st.text_input("🚙 Vehicle Number", placeholder="MH12AB1234")
    
    st.markdown("---")
    
    if st.button("Next: Select Location →", type="primary", use_container_width=True):
        # Validation
        if not name or not phone or not email or not vehicle_number:
            st.error("❌ Please fill all fields!")
        elif len(phone) != 10 or not phone.isdigit():
            st.error("❌ Phone number must be 10 digits!")
        elif '@' not in email or '.' not in email:
            st.error("❌ Please enter a valid email!")
        else:
            st.session_state.user_data = {
                'name': name,
                'phone': phone,
                'email': email,
                'vehicle_number': vehicle_number
            }
            st.session_state.step = 2
            st.rerun()

# STEP 2: Location Selection
elif st.session_state.step == 2:
    st.header("📍 Step 2: Select Parking Location")
    
    # User info display
    with st.expander("👤 Your Information"):
        st.write(f"**Name:** {st.session_state.user_data['name']}")
        st.write(f"**Vehicle:** {st.session_state.user_data['vehicle_number']}")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🗺️ Interactive Map")
        st.info("Red pins = Parked cars | Blue pins = Moving cars | Colored markers = Parking locations")
        
        # Create and display map
        center_lat = 21.1458
        center_lng = 79.0882
        map_obj = create_map(center_lat, center_lng, parking_locations, st.session_state.selected_location)
        folium_static(map_obj, width=800, height=500)
    
    with col2:
        st.subheader("📍 Available Parking Locations")
        
        for location in parking_locations:
            available = location['total_slots'] - location['occupied']
            
            with st.container():
                st.markdown(f"**{location['name']}**")
                st.write(f"🟢 Available: {available}/{location['total_slots']}")
                
                if st.button(f"Select", key=f"loc_{location['id']}", use_container_width=True):
                    st.session_state.selected_location = location
                    st.rerun()
                
                st.markdown("---")
    
    st.subheader("📝 Or Enter Location Manually")
    manual_location = st.text_input("Enter your current location", placeholder="e.g., Sitabuldi, Nagpur")
    
    col_back, col_next = st.columns(2)
    with col_back:
        if st.button("← Back", use_container_width=True):
            st.session_state.step = 1
            st.rerun()
    
    with col_next:
        if st.button("Next: View Slots →", type="primary", use_container_width=True):
            if st.session_state.selected_location or manual_location:
                st.session_state.step = 3
                st.rerun()
            else:
                st.error("❌ Please select a location or enter manually!")

# STEP 3: Slot Selection
elif st.session_state.step == 3:
    st.header("🅿️ Step 3: Select Your Parking Slot")
    
    location = st.session_state.selected_location
    
    if location:
        st.success(f"📍 Selected Location: **{location['name']}**")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Slots", location['total_slots'])
        with col2:
            st.metric("Occupied", location['occupied'])
        with col3:
            available = location['total_slots'] - location['occupied']
            st.metric("Available", available)
        
        st.markdown("---")
        
        # Generate slots
        st.subheader("🟢 Available Slots")
        
        cols = st.columns(5)
        for i in range(1, location['total_slots'] + 1):
            col_idx = (i - 1) % 5
            with cols[col_idx]:
                is_available = i > location['occupied']
                
                if is_available:
                    if st.button(f"🟢 Slot {i}", key=f"slot_{i}", use_container_width=True):
                        # Calculate travel time (integrate your AI model here)
                        user_loc = [21.1500, 79.0900]  # Mock user location
                        travel_time = calculate_travel_time(user_loc, location)
                        
                        st.session_state.booked_slot = {
                            'slot_number': i,
                            'location': location['name'],
                            'travel_time': travel_time,
                            'booking_time': datetime.now(),
                            'estimated_arrival': datetime.now() + timedelta(minutes=travel_time)
                        }
                        st.session_state.step = 4
                        st.rerun()
                else:
                    st.button(f"🔴 Slot {i}", key=f"slot_{i}", disabled=True, use_container_width=True)
    
    col_back, col_next = st.columns(2)
    with col_back:
        if st.button("← Back to Map", use_container_width=True):
            st.session_state.step = 2
            st.rerun()

# STEP 4: Booking Confirmation
elif st.session_state.step == 4:
    st.header("✅ Booking Confirmed!")
    
    slot = st.session_state.booked_slot
    
    st.success("🎉 Your parking slot has been successfully booked!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Booking Details")
        st.write(f"**Name:** {st.session_state.user_data['name']}")
        st.write(f"**Vehicle:** {st.session_state.user_data['vehicle_number']}")
        st.write(f"**Location:** {slot['location']}")
        st.write(f"**Slot Number:** {slot['slot_number']}")
        st.write(f"**Booking Time:** {slot['booking_time'].strftime('%I:%M %p')}")
        st.write(f"**Estimated Arrival:** {slot['estimated_arrival'].strftime('%I:%M %p')}")
        
    with col2:
        st.subheader("⏱️ Travel Information")
        st.metric("Estimated Travel Time", f"{slot['travel_time']} mins")
        st.info(f"⚠️ Please arrive within **{slot['travel_time'] + 10} minutes** or your slot may be reallocated!")
        
        # Show directions button (integrate with maps API)
        if st.button("🗺️ Get Directions", type="primary", use_container_width=True):
            st.info("Opening directions... (Integrate with Google Maps/GPS)")
    
    st.markdown("---")
    
    # QR Code or Booking ID
    st.subheader("📱 Booking Reference")
    booking_id = f"PKG{slot['slot_number']}{datetime.now().strftime('%H%M%S')}"
    st.code(booking_id, language=None)
    st.caption("Show this ID at the parking entrance")
    
    # Navigation options
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🏠 Back to Home", use_container_width=True):
            # Reset session
            st.session_state.step = 1
            st.session_state.selected_location = None
            st.session_state.booked_slot = None
            st.rerun()
    
    with col2:
        if st.button("📧 Email Receipt", use_container_width=True):
            st.success("Receipt sent to your email!")
    
    with col3:
        if st.button("📱 SMS Reminder", use_container_width=True):
            st.success("SMS reminder sent!")

# Sidebar - System Status
with st.sidebar:
    st.header("🔧 System Status")
    st.metric("Active Bookings", "47")
    st.metric("Available Spots", "123")
    st.metric("System Load", "Normal", delta="✓")
    
    st.markdown("---")
    st.subheader("📊 Quick Stats")
    st.write("🚗 Total Vehicles: 234")
    st.write("🅿️ Total Capacity: 170")
    st.write("⏱️ Avg Wait Time: 2 mins")
    
    st.markdown("---")
    st.info("💡 **Tip:** Arrive within the estimated time to keep your slot!")

# Footer
st.markdown("---")
st.caption("Powered by AI | Smart Parking System v1.0")