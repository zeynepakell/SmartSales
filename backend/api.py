import sys
from pathlib import Path
from flask import Flask, jsonify, request
from flasgger import Swagger


project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from src.database import get_connection

app = Flask(__name__)
swagger = Swagger(app)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "SmartSales API çalışıyor!",
        "status": "success"
    })


@app.route("/health", methods=["GET"])
def health():
    """
    API sağlık kontrolü
    ---
    tags:
      - System
    responses:
      200:
        description: API çalışıyor
        schema:
          type: object
          properties:
            status:
              type: string
              example: healthy
    """
    return jsonify({
        "status": "healthy"
    })


@app.route("/db-check", methods=["GET"])
def db_check():
    """
    Veritabanı bağlantısını ve kayıt sayılarını kontrol et
    ---
    tags:
      - Database
    responses:
      200:
        description: Veritabanı bağlantısı başarılı
      500:
        description: Veritabanı bağlantı hatası
    """

    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM sales")
        sales_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM predictions")
        predictions_count = cursor.fetchone()[0]

        cursor.close()

        return jsonify({
            "status": "success",
            "database": "connected",
            "sales_count": sales_count,
            "predictions_count": predictions_count
        })

    except Exception as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500

    finally:
        if connection:
            connection.close()
@app.route("/sales", methods=["GET"])
def get_sales():
    """
    Satış kayıtlarını listele
    ---
    tags:
      - Sales
    parameters:
      - name: limit
        in: query
        type: integer
        required: false
        default: 20
        description: Getirilecek kayıt sayısı (1-100)
      - name: store_id
        in: query
        type: integer
        required: false
        description: Mağaza numarası
      - name: item_id
        in: query
        type: integer
        required: false
        description: Ürün numarası
    responses:
      200:
        description: Satış kayıtları başarıyla getirildi
      400:
        description: Geçersiz limit değeri
    """
    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        limit = request.args.get("limit", default=100000, type=int)
        store_id = request.args.get("store_id", type=int)
        item_id = request.args.get("item_id", type=int)

        if limit < 1 or limit > 100000:
         return jsonify({
          "status": "error",
          "message": "Limit 1 ile 100000 arasında olmalıdır."
         }), 400

        query = """
            SELECT sale_id, sale_date, store_id, item_id, sales
            FROM sales
            WHERE (%s IS NULL OR store_id = %s)
              AND (%s IS NULL OR item_id = %s)
            ORDER BY sale_date DESC
            LIMIT %s
        """

        cursor.execute(
            query,
            (store_id, store_id, item_id, item_id, limit)
        )

        rows = cursor.fetchall()

        sales_data = [
            {
                "sale_id": row[0],
                "sale_date": row[1].isoformat(),
                "store_id": row[2],
                "item_id": row[3],
                "sales": row[4]
            }
            for row in rows
        ]

        cursor.close()

        return jsonify({
            "status": "success",
            "count": len(sales_data),
            "sales": sales_data
        })

    except Exception as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500

    finally:
        if connection:
            connection.close()
@app.route("/predictions", methods=["GET"])
def get_predictions():
    """
    Tahmin sonuçlarını listele
    ---
    tags:
      - Predictions
    parameters:
      - name: limit
        in: query
        type: integer
        required: false
        default: 20
        description: Getirilecek kayıt sayısı (1-100)
      - name: store_id
        in: query
        type: integer
        required: false
        description: Mağaza numarası
      - name: item_id
        in: query
        type: integer
        required: false
        description: Ürün numarası
    responses:
      200:
        description: Tahmin kayıtları başarıyla getirildi
      400:
        description: Geçersiz limit değeri
    """
    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        limit = request.args.get("limit", default=1000, type=int)
        store_id = request.args.get("store_id", type=int)
        item_id = request.args.get("item_id", type=int)

        if limit < 1 or limit > 1000:
            return jsonify({
                "status": "error",
                "message": "Limit 1 ile 1000 arasında olmalıdır."
            }), 400

        query = """
            SELECT prediction_id, prediction_date, store_id,
                   item_id, predicted_sales, actual_sales
            FROM predictions
            WHERE (%s IS NULL OR store_id = %s)
              AND (%s IS NULL OR item_id = %s)
            ORDER BY prediction_date DESC
            LIMIT %s
        """

        cursor.execute(
            query,
            (store_id, store_id, item_id, item_id, limit)
        )

        rows = cursor.fetchall()

        predictions_data = [
            {
                "prediction_id": row[0],
                "prediction_date": row[1].isoformat(),
                "store_id": row[2],
                "item_id": row[3],
                "predicted_sales": float(row[4]),
                "actual_sales": row[5]
            }
            for row in rows
        ]

        cursor.close()

        return jsonify({
            "status": "success",
            "count": len(predictions_data),
            "predictions": predictions_data
        })

    except Exception as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500

    finally:
        if connection:
            connection.close()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
