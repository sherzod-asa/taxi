import os
import requests
import logging
from collections import OrderedDict
from flask import render_template, request, jsonify
from app import app

# API configuration
GRAPHHOPPER_API_KEY = os.environ.get("GRAPHHOPPER_API_KEY", "")
DADATA_API_KEY = os.environ.get("DADATA_API_KEY", "")
DADATA_SECRET_KEY = os.environ.get("DADATA_SECRET_KEY", "")

# Pricing configuration (rubles per km) - ordered by price

PRICING_TIERS = OrderedDict([
    ('economy', {'name': 'Эконом', 'price_per_km': 30, 'description': 'Комфортная поездка по доступной цене'}),
    ('comfort', {'name': 'Комфорт', 'price_per_km': 45, 'description': 'Повышенный комфорт и качество'}),
    ('business', {'name': 'Бизнес', 'price_per_km': 60, 'description': 'Премиальный сервис для деловых поездок'}),
    ('premium', {'name': 'Премиум', 'price_per_km': 80, 'description': 'Максимальный комфорт и роскошь'})
])

@app.route('/')
def index():
    """Main page with calculator and car categories"""
    return render_template('index.html', pricing_tiers=PRICING_TIERS)

@app.route('/api/suggest-cities', methods=['POST'])
def suggest_cities():
    """Get city suggestions from DaData API"""
    try:
        query = request.json.get('query', '').strip()
        if len(query) < 2:
            return jsonify({'suggestions': []})

        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'Authorization': f'Token {DADATA_API_KEY}',
            'X-Secret': DADATA_SECRET_KEY
        }

        data = {
            'query': query,
            'count': 10,
            'locations': [{'country': '*'}],
            'restrict_value': True
        }

        response = requests.post(
            'https://suggestions.dadata.ru/suggestions/api/4_1/rs/suggest/address',
            json=data,
            headers=headers,
            timeout=5
        )

        if response.status_code == 200:
            suggestions = response.json().get('suggestions', [])
            cities = []
            for suggestion in suggestions:
                data = suggestion.get('data', {})
                if data.get('city'):
                    city_name = data['city']
                    region = data.get('region', '')
                    display_name = f"{city_name}, {region}" if region else city_name
                    
                    cities.append({
                        'name': city_name,
                        'display_name': display_name,
                        'lat': data.get('geo_lat'),
                        'lon': data.get('geo_lon')
                    })
            
            return jsonify({'suggestions': cities})
        else:
            logging.error(f"DaData API error: {response.status_code}")
            return jsonify({'error': 'Ошибка получения предложений городов'}), 500

    except Exception as e:
        logging.error(f"Error in suggest_cities: {str(e)}")
        return jsonify({'error': 'Ошибка сервера'}), 500

@app.route('/api/calculate-distance', methods=['POST'])
def calculate_distance():
    """Calculate distance between two cities using GraphHopper API"""
    try:
        data = request.json
        from_city = data.get('from_city', {})
        to_city = data.get('to_city', {})

        if not from_city.get('lat') or not from_city.get('lon') or not to_city.get('lat') or not to_city.get('lon'):
            return jsonify({'error': 'Координаты городов не найдены'}), 400

        # GraphHopper Routing API
        url = 'https://graphhopper.com/api/1/route'
        params = {
            'point': [f"{from_city['lat']},{from_city['lon']}", f"{to_city['lat']},{to_city['lon']}"],
            'vehicle': 'car',
            'key': GRAPHHOPPER_API_KEY,
            'calc_points': 'false',
            'instructions': 'false'
        }

        response = requests.get(url, params=params, timeout=10)

        if response.status_code == 200:
            route_data = response.json()
            paths = route_data.get('paths', [])
            
            if paths:
                distance_meters = paths[0].get('distance', 0)
                time_ms = paths[0].get('time', 0)
                
                distance_km = round(distance_meters / 1000, 1)
                time_hours = round(time_ms / (1000 * 60 * 60), 1)
                
                # Calculate prices for all tiers
                prices = {}
                for tier_key, tier_info in PRICING_TIERS.items():
                    prices[tier_key] = {
                        'name': tier_info['name'],
                        'price': round(distance_km * tier_info['price_per_km']),
                        'description': tier_info['description']
                    }

                return jsonify({
                    'distance_km': distance_km,
                    'time_hours': time_hours,
                    'prices': prices,
                    'from_city': from_city['name'],
                    'to_city': to_city['name']
                })
            else:
                return jsonify({'error': 'Маршрут не найден'}), 404
        else:
            error_response = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
            error_message = error_response.get('message', 'Неизвестная ошибка')
            logging.error(f"GraphHopper API error: {response.status_code}, Response: {response.text}")
            
            if response.status_code == 400:
                return jsonify({'error': 'Невозможно построить маршрут между выбранными городами. Попробуйте другие города.'}), 400
            else:
                return jsonify({'error': 'Ошибка расчета маршрута. Попробуйте позже.'}), 500

    except Exception as e:
        logging.error(f"Error in calculate_distance: {str(e)}")
        return jsonify({'error': 'Ошибка сервера'}), 500

@app.errorhandler(404)
def not_found(error):
    return render_template('index.html', pricing_tiers=PRICING_TIERS), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('index.html', pricing_tiers=PRICING_TIERS), 500
