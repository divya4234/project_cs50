from flask import Flask, render_template, request, redirect, url_for, jsonify
import cs50

app = Flask(__name__)

# Initialize database connection
db = cs50.SQL("sqlite:///carbonlens.db")

# Define AQI categories and preventive measures
AQI_CATEGORIES = {
    "good": (0, 50, "Good", "Air quality is satisfactory, and air pollution poses little or no risk."),
    "moderate": (51, 100, "Moderate", "Air quality is acceptable. However, there may be a risk for some people, particularly those who are unusually sensitive to air pollution."),
    "unhealthy_sensitive": (101, 150, "Unhealthy for Sensitive Groups", "Members of sensitive groups may experience health effects. The general public is less likely to be affected."),
    "unhealthy": (151, 200, "Unhealthy", "Everyone may begin to experience health effects; members of sensitive groups may experience more serious health effects."),
    "very_unhealthy": (201, 300, "Very Unhealthy", "Health alert: everyone may experience more serious health effects."),
    "hazardous": (301, 500, "Hazardous", "Health warning of emergency conditions. The entire population is more likely to be affected.")
}

def get_aqi_category(aqi):
    """Determine AQI category based on AQI value"""
    for category, (min_val, max_val, name, description) in AQI_CATEGORIES.items():
        if min_val <= aqi <= max_val:
            return {"category": category, "name": name, "description": description}
    return {"category": "hazardous", "name": "Hazardous", "description": AQI_CATEGORIES["hazardous"][3]}

def get_aqi_color(aqi):
    """Calculate color based on AQI value using formula
    Returns hex color code from green (good) to red (hazardous)
    """
    if aqi <= 50:
        return "#27ae60"  # Green - Good
    elif aqi <= 100:
        return "#f39c12"  # Yellow - Moderate
    elif aqi <= 150:
        return "#e67e22"  # Orange - Unhealthy for Sensitive Groups
    elif aqi <= 200:
        return "#e74c3c"  # Red - Unhealthy
    elif aqi <= 300:
        return "#8e44ad"  # Purple - Very Unhealthy
    else:
        return "#c0392b"  # Dark Red - Hazardous

def get_preventive_measures(aqi):
    """Get preventive measures based on AQI value"""
    if aqi <= 50:
        return [
            "Enjoy outdoor activities normally",
            "Keep windows open for ventilation",
            "Maintain regular exercise routine"
        ]
    elif aqi <= 100:
        return [
            "Sensitive individuals should reduce prolonged outdoor exertion",
            "Keep windows closed during peak pollution hours",
            "Use air purifiers if available"
        ]
    elif aqi <= 150:
        return [
            "Sensitive groups should avoid outdoor activities",
            "Wear N95 masks when going outside",
            "Keep windows and doors closed",
            "Use air purifiers indoors"
        ]
    elif aqi <= 200:
        return [
            "Everyone should reduce outdoor activities",
            "Wear N95 masks when outside",
            "Keep all windows and doors closed",
            "Use air purifiers and maintain indoor air quality",
            "Avoid outdoor exercise"
        ]
    elif aqi <= 300:
        return [
            "Avoid all outdoor activities",
            "Wear N95 masks if you must go outside",
            "Keep all windows and doors tightly closed",
            "Use high-efficiency air purifiers",
            "Consider staying indoors",
            "Monitor health symptoms"
        ]
    else:
        return [
            "Stay indoors as much as possible",
            "Wear N95 masks if you must go outside",
            "Keep all windows and doors sealed",
            "Use high-efficiency air purifiers continuously",
            "Avoid all outdoor exercise",
            "Seek medical attention if experiencing breathing difficulties",
            "Consider relocating temporarily if possible"
        ]

@app.route("/")
def index():
    """Homepage with city dropdown"""
    cities = db.execute("SELECT id, name FROM cities ORDER BY name")
    return render_template("index.html", cities=cities)

@app.route("/api/map-data")
def map_data():
    """API endpoint to return city data with coordinates for map"""
    cities = db.execute("SELECT id, name, pm25, no2, aqi, latitude, longitude FROM cities")
    
    # Add color to each city based on AQI
    for city in cities:
        city["color"] = get_aqi_color(city["aqi"])
        city["aqi_category"] = get_aqi_category(city["aqi"])["name"]
    
    return jsonify(cities)

@app.route("/city", methods=["POST"])
def city():
    """Display air quality data for selected city"""
    city_id = request.form.get("city_id")
    
    if not city_id:
        return redirect(url_for("index"))
    
    city_data = db.execute("SELECT * FROM cities WHERE id = ?", city_id)
    
    if not city_data:
        return redirect(url_for("index"))
    
    city_info = city_data[0]
    aqi_info = get_aqi_category(city_info["aqi"])
    measures = get_preventive_measures(city_info["aqi"])
    
    return render_template("city.html", 
                         city=city_info, 
                         aqi_info=aqi_info, 
                         measures=measures)

@app.route("/map")
def map_view():
    """Map view page showing emission hotspots"""
    return render_template("map.html")

@app.route("/about")
def about():
    """About page"""
    return render_template("about.html")

@app.route("/report", methods=["GET", "POST"])
def report():
    """Allow users to report pollution issues"""
    if request.method == "POST":
        issue_description = request.form.get("description")
        location = request.form.get("location")

        if issue_description and location:
            db.execute("INSERT INTO reports (description, location) VALUES (?, ?)", issue_description, location)
            return redirect(url_for("index"))

    return render_template("report.html")

if __name__ == "__main__":
    app.run(debug=True, port=5001)


