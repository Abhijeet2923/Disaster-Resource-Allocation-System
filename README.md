# Disaster Response and Resource Allocation System

A Python-based offline disaster management platform that helps monitor disaster incidents, manage emergency resources, visualize affected areas on a map, and allocate supplies efficiently using priority and distance-based logic.

---

# Overview

This project was developed as part of my college academics the **Programming in Python** subject to demonstrate the practical application of Python in building a complete real-world system.

The system provides:

- Disaster monitoring dashboard
- Resource management
- Interactive geospatial visualization
- Route generation between resources and disaster zones
- Drone tracking simulation
- Priority-based resource allocation

The entire application is built using Python and works completely offline.

---

# Features

## Disaster Management
- Add new disaster incidents
- Track severity levels
- Monitor incident status

## Resource Management
- Add resource centers dynamically
- Store quantity and location coordinates
- Manage emergency supplies

## Intelligent Allocation
- Priority-based allocation
  - High → Medium → Low
- Distance-based resource selection
- Resource shortage detection

## Interactive Map Visualization
- Disaster markers
- Resource center markers
- Route visualization
- Drone movement simulation
- Severity-based color coding

## Dashboard Analytics
- Active disasters
- Pending cases
- Completed cases
- Active drones

## Offline System
- No internet required
- Uses SQLite for local persistent storage

---

# Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Core programming language |
| Streamlit | User Interface |
| SQLite | Database |
| Pandas | Data processing |
| PyDeck | Geospatial visualization |

---

# Project Structure

```text
DisasterResponse/
│
├── app.py              # Main application UI
├── database.py         # Database operations
├── routes.py           # Allocation and routing logic
├── map.py              # Map rendering and visualization
├── disaster.db         # SQLite database
│
├── requirements.txt
└── README.md