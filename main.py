from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean
import random


app = Flask(__name__)

# CREATE DB
class Base(DeclarativeBase):
    pass
# Connect to Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)


# Cafe TABLE Configuration
class Cafe(db.Model):

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    map_url: Mapped[str] = mapped_column(String(500), nullable=False)
    img_url: Mapped[str] = mapped_column(String(500), nullable=False)
    location: Mapped[str] = mapped_column(String(250), nullable=False)
    seats: Mapped[str] = mapped_column(String(250), nullable=False)
    has_toilet: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_wifi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_sockets: Mapped[bool] = mapped_column(Boolean, nullable=False)
    can_take_calls: Mapped[bool] = mapped_column(Boolean, nullable=False)
    coffee_price: Mapped[str] = mapped_column(String(250), nullable=True)

    def to_dict(self):
        dictionary={}
        for column in self.__table__.columns:
            dictionary[column.name]= getattr(self, column.name)
        return dictionary

with app.app_context():
    db.create_all()



@app.route("/")
def home():
    return render_template("index.html")


@app.route("/random")
def get_random_cafe():
    result=db.session.execute(db.select(Cafe))
    all_cafes= result.scalars().all()
    random_cafe= random.choice(all_cafes)
    return jsonify(
        cafe={
        #Omit the id from the response
        # "id": random_cafe.id,
        "name": random_cafe.name,
        "map_url": random_cafe.map_url,
        "img_url": random_cafe.img_url,
        "location": random_cafe.location,
        "seats": random_cafe.seats,
        "has_toilet": random_cafe.has_toilet,
        "has_wifi": random_cafe.has_wifi,
        "has_sockets": random_cafe.has_sockets,
        "can_take_calls": random_cafe.can_take_calls,
        "coffee_price": random_cafe.coffee_price,
        }
    )


# HTTP GET - Read Record

@app.route("/all")
def get_all_cafes():
    result= db.session.execute(db.select(Cafe))
    all_cafes=result.scalars().all()        # list of objects ie rows
    cafe_list=[]
    for cafe in all_cafes:
        single_cafe= cafe.to_dict()         # converts each row data ie cafe to dictionary
        cafe_list.append(single_cafe)
    return jsonify(cafes=cafe_list)


@app.route("/search")
def search_cafe():
    query_loc=request.args.get("loc")
    result= db.session.execute(db.select(Cafe).where(Cafe.location==query_loc))
    requested_cafes= result.scalars().all()
    cafe_list=[]
    for cafe in requested_cafes:
        cafe_list.append(cafe.to_dict())
    not_found={"Not found": "Sorry, we don't have a cafe in that location"}
    if not requested_cafes:
        return jsonify(error= not_found)
    else:
        return jsonify(cafes= cafe_list)


# HTTP POST - Create Record

@app.route("/add", methods=["GET", "POST"])
def add_a_cafe():
    new_cafe=Cafe(
        name=request.form.get("name"),
        map_url=request.form.get("map_url"),
        img_url=request.form.get("img_url"),
        location=request.form.get("location"),
        seats=request.form.get("seats"),
        has_toilet=bool(request.form.get("has_toilet")),
        has_wifi=bool(request.form.get("has_wifi")),
        has_sockets=bool(request.form.get("has_sockets")),
        can_take_calls= bool(request.form.get("can_take_calls")),
        coffee_price= request.form.get("coffee_price"),
    )
    db.session.add(new_cafe)
    db.session.commit()
    msg={"success":"Successfully added a cafe!"}
    return jsonify(response=msg)


# HTTP PUT/PATCH - Update Record

@app.route("/update-price/<int:cafe_id>", methods=["GET","PATCH"])
def update_price(cafe_id):
    new_price= request.args.get("new_price")
    requested_cafe= db.session.get(Cafe, cafe_id)
    if requested_cafe:
        requested_cafe.coffee_price=new_price
        db.session.commit()
        msg={"Success":"Successfully updated"}
        return jsonify(success=msg), 200
    else:
        msg = {"Not found": "Sorry"}
        return jsonify(error=msg), 404


# HTTP DELETE - Delete Record

@app.route("/report-closed/<int:cafe_id>", methods=["DELETE"])
def delete_cafe(cafe_id):
    key= request.args.get("api-key")
    if key=="TopSecretAPIKey":
        cafe= db.session.get(Cafe, cafe_id)
        if cafe:
            db.session.delete(cafe)
            db.session.commit()
            msg = {"Success": f"Successfully deleted cafe: {cafe.name}"}
            return jsonify(deleted=msg), 200
        else:
            msg = {"Not found": "Sorry"}
            return jsonify(error=msg), 404
    else:
        msg = {"Wrong API key": "Sorry"}
        return jsonify(error=msg), 403


if __name__ == '__main__':
    app.run(debug=True)
