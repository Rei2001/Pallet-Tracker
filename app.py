from datetime import date
from flask import Flask, flash, redirect, render_template, request, url_for
from db import (
    add_customer,
    add_movement,
    delete_movement,
    get_customers_with_summary,
    get_movements,
    init_db,
)

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-prod"
init_db()


@app.route("/", methods=["GET"])
def index():
    selected_customer_id = request.args.get("customer_id", type=int)
    customers = get_customers_with_summary()
    movements = get_movements(selected_customer_id)
    return render_template(
        "index.html",
        customers=customers,
        movements=movements,
        selected_customer_id=selected_customer_id,
        today=date.today().isoformat(),
    )


@app.route("/customers", methods=["POST"])
def create_customer():
    name = request.form.get("name", "")
    try:
        add_customer(name)
        flash("Customer berhasil ditambahkan.", "success")
    except Exception as exc:
        flash(f"Gagal menambah customer: {exc}", "error")
    return redirect(url_for("index"))


@app.route("/movements", methods=["POST"])
def create_movement():
    try:
        customer_id = int(request.form.get("customer_id", ""))
        movement_type = request.form.get("movement_type", "")
        quantity = int(request.form.get("quantity", "0"))
        movement_date = request.form.get("movement_date", "")
        notes = request.form.get("notes", "")

        add_movement(customer_id, movement_type, quantity, movement_date, notes)
        flash("Pencatatan palet berhasil disimpan.", "success")
    except Exception as exc:
        flash(f"Gagal menyimpan transaksi: {exc}", "error")
    return redirect(url_for("index"))


@app.route("/movements/<int:movement_id>/delete", methods=["POST"])
def remove_movement(movement_id: int):
    try:
        delete_movement(movement_id)
        flash("Transaksi berhasil dihapus.", "success")
    except Exception as exc:
        flash(f"Gagal menghapus transaksi: {exc}", "error")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)