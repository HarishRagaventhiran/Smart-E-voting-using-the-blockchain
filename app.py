from flask import Flask, render_template, request
import hashlib
import datetime
import sqlite3

app = Flask(__name__)

# ------------------ Database Setup ------------------

def get_db_connection():
    conn = sqlite3.connect('election.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS blocks (
            block_index INTEGER PRIMARY KEY,
            timestamp TEXT,
            register_number TEXT,
            party TEXT,
            previous_hash TEXT,
            hash TEXT
        )
    ''')
    conn.commit()
    conn.close()

# ------------------ Blockchain ------------------

class Block:
    def __init__(self, index, register_number, party, previous_hash, timestamp=None, block_hash=None):
        self.index = index
        self.timestamp = timestamp if timestamp else str(datetime.datetime.now())
        self.register_number = register_number
        self.party = party
        self.previous_hash = previous_hash
        self.hash = block_hash if block_hash else self.calculate_hash()

    def calculate_hash(self):
        data = str(self.index) + self.timestamp + self.register_number + self.party + self.previous_hash
        return hashlib.sha256(data.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = []
        conn = get_db_connection()
        rows = conn.execute("SELECT * FROM blocks ORDER BY block_index ASC").fetchall()
        if not rows:
            genesis = Block(0, "0", "Genesis", "0")
            self.chain.append(genesis)
            conn.execute("INSERT INTO blocks (block_index, timestamp, register_number, party, previous_hash, hash) VALUES (?, ?, ?, ?, ?, ?)",
                         (genesis.index, genesis.timestamp, genesis.register_number, genesis.party, genesis.previous_hash, genesis.hash))
            conn.commit()
        else:
            for row in rows:
                block = Block(row['block_index'], row['register_number'], row['party'], row['previous_hash'], row['timestamp'], row['hash'])
                self.chain.append(block)
        conn.close()

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, register_number, party):
        prev_block = self.get_latest_block()
        new_block = Block(len(self.chain), register_number, party, prev_block.hash)
        self.chain.append(new_block)
        
        conn = get_db_connection()
        conn.execute("INSERT INTO blocks (block_index, timestamp, register_number, party, previous_hash, hash) VALUES (?, ?, ?, ?, ?, ?)",
                     (new_block.index, new_block.timestamp, new_block.register_number, new_block.party, new_block.previous_hash, new_block.hash))
        conn.commit()
        conn.close()


# ------------------ Voting Data Helpers ------------------

def get_parties():
    # Base structure
    parties = {
        "Party A": 0,
        "Party B": 0,
        "Party C": 0
    }
    
    conn = get_db_connection()
    # index > 0 to skip genesis block
    rows = conn.execute("SELECT party, COUNT(*) as count FROM blocks WHERE block_index > 0 GROUP BY party").fetchall()
    conn.close()
    
    for row in rows:
        if row['party'] in parties:
            parties[row['party']] = row['count']
    return parties


# ------------------ Routes ------------------

@app.route('/')
def home():
    return render_template('index.html', parties=get_parties())


@app.route('/vote', methods=['POST'])
def vote():
    name = request.form['name']
    register_number = request.form['register_number']
    choice = request.form['party']

    # Check if voted
    conn = get_db_connection()
    existing = conn.execute("SELECT 1 FROM blocks WHERE register_number = ?", (register_number,)).fetchone()
    conn.close()
    
    if existing:
        return render_template('index.html', parties=get_parties(), message="⚠️ This Register Number has already voted.")

    # Add to blockchain (this also saves to database)
    blockchain.add_block(register_number, choice)

    return render_template('index.html', parties=get_parties(), message=f"✅ Thank you {name}, your vote for {choice} has been recorded.")


@app.route('/results')
def results():
    return render_template('results.html', parties=get_parties())


@app.route('/blockchain')
def view_blockchain():
    return render_template('blockchain.html', chain=blockchain.chain)

# ------------------ Initialization ------------------
init_db()
blockchain = Blockchain()

# ------------------ Run ------------------

if __name__ == "__main__":
    app.run(debug=True)