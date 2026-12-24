import streamlit as st

from desk import look_up, parse, pending

st.set_page_config(page_title="Booking desk", layout="wide")
st.title("DJ booking desk")
st.caption("Synthetic booking inbox · Review only · No messages are sent")
booked = """Date: 2027-07-17
Set: 23:00–01:00
Zone: Europe/Amsterdam
Venue: Canal Room"""
options = {
    "Overlapping set": "01:30–03:00",
    "Later slot": "04:00–05:00",
    "Missing details": None,
}
selection = st.radio("Try an enquiry", list(options), horizontal=True)
slot = options[selection]
example = "Date: 2027-07-18\nZone: Europe/Berlin\nVenue: Park Stage"
if slot:
    example += "\nSet: " + slot
left, right = st.columns(2)
body = left.text_area("Incoming message", example, key=selection, height=190)
left.caption("Confirmed set")
left.code(booked)
travel = right.slider("Minimum gap in minutes", 0, 600, 180, 15)
answered = right.checkbox("Already replied")
thread = [{"direction": "in"}]
if answered:
    thread.append({"direction": "out"})
if pending(thread):
    result = look_up(body, [parse(booked)[0]], travel)
    right.subheader(result["status"])
    right.text(result["reason"])
    right.text_area("Draft for review", result["draft"], height=170)
else:
    right.success("No reply due")
