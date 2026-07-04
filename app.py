import os
from flask import Flask, request, jsonify, url_for, make_response, Response
from flask_restful import reqparse
from crime_stats import *
from postcode_mapping import *
from auth import *
from flask_cors import CORS
from werkzeug.contrib.atom import AtomFeed, FeedEntry

MONGODB_URI = os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/crime_stats')

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})


@app.route('/')
def hello_world():
    return 'Hello World!'


@app.route('/crime_stats', methods=['POST'])
@admin_required
def create_entry():
    lga_name = request.values.get('lgaName')
    postcode = request.values.get('postcode')
    r_id, r_lga, r_updated = '', '', ''
    result_group = []

    if lga_name is not None:
        if lga_name.find(",") == -1:
            try:
                r_id, r_lga, r_updated = check_db(lga_name)
            except:
                response = make_response('Not found', 404)
                return response
            url = url_for('get_entry_by_id', entry_id=r_id)
            if request.headers.get('Content-Type') == 'application/atom+xml':
                entry = FeedEntry(url=url, updated=r_updated, title=r_lga + ' Crime Stats',
                                  content_type="application/xml")
                return entry.to_string()
            else:
                response = make_response(
                    jsonify(id=url, title=r_lga + ' Crime Stats', updated=r_updated, author='admin'), 201)
                return response

            # response.headers._list.append(('Access-Control-Allow-Origin', '*'))

        else:
            collection = []
            # print("lga pre split", lga_name)
            lga_name = lga_name.split(",")
            # print("lga post split", lga_name)
            result_group = check_db_list(lga_name)
            # print(result_group)
            for res in result_group:
                url = url_for('get_entry_by_id', entry_id=res[0])
                collection.append({'id': url, 'lga': res[1], 'updated': res[2]})

            if request.headers['Content-Type'] == 'application/atom+xml':
                entries = []
                for e in collection:
                    entry = FeedEntry(url=e['id'], updated=e['updated'], title=e['lga'] + ' Crime Stats',
                                      content_type="application/xml")
                    entries.append(entry.to_string())
                response = make_response(str(entries), 201)
                return response
            else:
                response = make_response(jsonify(collection), 201)
                return response

    if postcode is not None:
        found_lgas = check_db_postcode(postcode)
        print("found_lgas: ", found_lgas)
        response = make_response(jsonify(found_lgas), 200)
        return response


@app.route('/crime_stats/<entry_id>', methods=['GET'])
@login_required
def get_entry_by_id(entry_id):
    entry_id = int(entry_id)
    connect(host=MONGODB_URI)
    if len(Sheet.objects(id=entry_id)) == 1:
        for s in Sheet.objects(id=entry_id):
            url = url_for('get_entry_by_id', entry_id=s.id)
            if request.headers['Content-Type'] == 'application/json':
                response = make_response(jsonify(id=url, lga=s.lga, updated=s.updated, content=s.data), 200)
            else:
                entry = FeedEntry(url=url, updated=s.updated, title=s.lga + ' Crime Stats', content=s.data, content_type="application/xml")
                return entry.to_string()
    else:
        response = make_response('Not found', 404)
    # response.headers._list.append(('Access-Control-Allow-Origin', '*'))
    return response


@app.route('/crime_collection', methods=['GET'])
@login_required
def get_collection():
    collection = []
    connect(host=MONGODB_URI)
    for s in Sheet.objects:
        url = url_for('get_entry_by_id', entry_id=s.id)
        collection.append({'id': url, 'lga': s.lga, 'updated': s.updated})
    if request.headers['Content-Type'] == 'application/json':
        response = make_response(jsonify(collection), 200)
    # response.headers._list.append(('Access-Control-Allow-Origin', '*'))
        return response
    else:
        feed = AtomFeed(title='Current Crime Statistics Collection', feed_url='/crime_collection', author='admin')
        for rec in collection:
            feed.add(title=rec['lga'] + ' Crime Stats', url=rec['id'], updated=rec['updated'])
        print(feed)
        return feed.get_response()


@app.route('/crime_stats/<entry_id>', methods=['DELETE'])
@admin_required
def delete_entry_by_id(entry_id):
    entry_id = int(entry_id)
    connect(host=MONGODB_URI)
    if len(Sheet.objects(id=entry_id)) == 1:
        Sheet.objects(id=entry_id).delete()
        response = make_response('Entry deleted', 200)
    else:
        response = make_response('Not found', 404)
    # response.headers._list.append(('Access-Control-Allow-Origin', '*'))
    return response


@app.route("/auth", methods=['GET'])
def generate_token():
    parser = reqparse.RequestParser()
    parser.add_argument('username', type=str)
    parser.add_argument('password', type=str)
    args = parser.parse_args()
    username = args.get("username")
    password = args.get("password")
    s = Serializer(SECRET_KEY, expires_in=6000)
    token = s.dumps(username)
    if username == 'admin' and password == 'admin':
        response = make_response(jsonify(token=token.decode()), 200)
        # response.headers._list.append(('Access-Control-Allow-Origin', '*'))
        return response
    if username == 'guest' and password == 'guest':
        response = make_response(jsonify(token=token.decode()), 200)
        # response.headers._list.append(('Access-Control-Allow-Origin', '*'))
        return response
    response = make_response("User/password error", 404)
    # response.headers._list.append(('Access-Control-Allow-Origin', '*'))
    return response


if __name__ == '__main__':
    app.run(debug=True)
