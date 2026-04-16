import sqlite3
import json
from datetime import datetime

conn = sqlite3.connect('revalida.db')
cursor = conn.cursor()

# Criar tabelas
cursor.executescript('''
CREATE TABLE IF NOT EXISTS stations (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    specialty TEXT,
    level TEXT,
    location TEXT,
    time_minutes INTEGER DEFAULT 10,
    scenario_description TEXT,
    infrastructure TEXT,
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS actor_checklists (
    id INTEGER PRIMARY KEY,
    station_id INTEGER,
    patient_name TEXT,
    age INTEGER,
    behavior TEXT,
    spontaneous_info TEXT,
    forbidden_info TEXT
);

CREATE TABLE IF NOT EXISTS doctor_checklist_items (
    id INTEGER PRIMARY KEY,
    station_id INTEGER,
    item_number INTEGER,
    description TEXT,
    adequate REAL,
    partial REAL,
    inadequate REAL DEFAULT 0,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS station_prints (
    id INTEGER PRIMARY KEY,
    station_id INTEGER,
    print_name TEXT,
    content TEXT
);
''')

# Inserir a estação (todos os dados que você enviou)
station_data = {
    "name": "Atendimento Inicial do Trauma - Pneumotórax Hipertensivo",
    "specialty": "Cirurgia / Trauma",
    "level": "Atenção secundária à saúde",
    "location": "Unidade de pronto socorro - hospital de médio porte",
    "time_minutes": 10,
    "scenario_description": "Você está de plantão na emergência de um hospital de médio porte e vai atender uma paciente de 25 anos de idade, vítima de trauma automobilístico de tipo colisão frontal contra um poste de concreto, sem cinto de segurança. A paciente se apresenta sonolenta, gemente, desorientada em tempo e espaço. Escala de coma de Glasgow 13. Ao exame físico, mostrou-se hipocorada (+/4+), taquipnéica (27 irpm), taquicárdica (FC 110 bpm), apresentando dor em tórax anterior.",
    "infrastructure": "Setor de radiologia convencional, laboratório de análises clínicas, leitos de internação, centro cirúrgico e banco de sangue. Não há plantão de ortopedia nem outras especialidades cirúrgicas."
}

cursor.execute('''
INSERT INTO stations (name, specialty, level, location, time_minutes, scenario_description, infrastructure, created_at)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
''', (station_data["name"], station_data["specialty"], station_data["level"], 
      station_data["location"], station_data["time_minutes"], 
      station_data["scenario_description"], station_data["infrastructure"], datetime.now().isoformat()))

station_id = cursor.lastrowid

# Actor Checklist
cursor.execute('''
INSERT INTO actor_checklists (station_id, patient_name, age, behavior, spontaneous_info, forbidden_info)
VALUES (?, ?, ?, ?, ?, ?)
''', (station_id, "Bianca", 25, 
      "Sonolenta, gemente, desorientada em tempo e espaço, voz fraca, tonta, com dor no lado direito do peito.",
      "Não me lembro bem o que aconteceu, só lembro de ver os bombeiros chegarem e de chegar aqui no hospital. Estou me sentindo um pouco tonta, com uma dor no lado direito do peito.",
      "Não revelar espontaneamente: sangramento ativo, achados completos do exame físico, diagnóstico."))

# Checklist do Médico (16 itens exatos)
checklist = [
    (1, "Avalia as vias aéreas e verbaliza que as vias aéreas estão pérvias.", 0.4, 0, 0, "Adequado: Verbaliza corretamente."),
    (2, "Verbaliza a necessidade de colocar a máscara de oxigênio.", 0.3, 0.15, 0, "Adequado: Verbaliza."),
    (3, "Verbaliza que o colar cervical não deve ser removido OU verbaliza manutenção do colar cervical OU verbaliza retirada do colar com estabilização manual da coluna.", 0.3, 0, 0, "Adequado: Verbaliza."),
    (4, "Realiza a avaliação clínica primária segundo o ABCDE, verbalizando A-B-C-D-E na sequência correta.", 0.9, 0.45, 0, "Adequado: Verbaliza corretamente os dados na sequência."),
    (5, "Verbaliza o diagnóstico de pneumotórax hipertensivo.", 1.0, 0, 0, "Adequado: Verbaliza corretamente."),
    (6, "Realiza a escolha do cateter (jelco ou abocath) n.º 14 OU n.º 16 OU n.º 18 para punção.", 0.8, 0, 0, "Adequado: Realiza adequadamente."),
    (7, "Verbaliza que a punção deve ser realizada no quinto OU quarto espaço intercostal, linha axilar média OU anterior à linha axilar média.", 1.4, 0, 0, "Adequado: Verbaliza."),
    (8, "Indica que deverá ser realizada drenagem torácica fechada após a punção de descompressão.", 0.8, 0, 0, "Adequado: Indica."),
    (9, "Verbaliza a drenagem no quinto/quarto espaço intercostal, entre a linha anterior e a linha axilar média.", 1.4, 0, 0, "Adequado: Verbaliza."),
    (10, "Solicita radiografia de tórax após a punção OU drenagem.", 0.5, 0, 0, "Adequado: Solicita."),
    (11, "Solicita monitorização da paciente indicando três ou mais parâmetros (FC, PA, SatO2, diurese, ECG).", 0.3, 0.15, 0, "Adequado: Indica três ou mais."),
    (12, "Após procedimentos, verbaliza reavaliação do aparelho respiratório OU ABCDE.", 0.5, 0, 0, "Adequado: Verbaliza."),
    (13, "Após procedimentos, verbaliza reavaliação do aparelho cardiovascular OU ABCDE.", 0.3, 0, 0, "Adequado: Verbaliza."),
    (14, "Solicita acesso venoso indicando calibre 14/16/18, veia periférica, 1-2L cristalóide.", 0.3, 0.15, 0, "Adequado: Indica os quatro itens."),
    (15, "Verbaliza exposição completa da paciente e prevenção de hipotermia.", 0.3, 0.15, 0, "Adequado: Verbaliza os dois itens."),
    (16, "Verbaliza que, no momento, NÃO será necessária a remoção da paciente.", 0.3, 0, 0, "Adequado: Verbaliza.")
]

for item in checklist:
    cursor.execute('''
    INSERT INTO doctor_checklist_items (station_id, item_number, description, adequate, partial, inadequate, notes)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (station_id, *item))

# Impressos
prints = [
    ("Impresso 1 - EXAME FÍSICO", "Pressão Arterial: 120 x 90 mmHg.\nFC: 125 bpm.\nFR: 32 irpm.\nSaturação oxigênio: 88%\nAparelho cardiovascular: Turgência jugular, bulhas normofonéticas sem sopros.\nAparelho respiratório: Murmúrio vesicular abolido à direita com hipertimpanismo.\nExame neurológico: Glasgow 13, pupilas isocóricas e fotorreagentes."),
    ("Impresso 2 - ABOCATH/JELCOS", "Procedimento realizado com cateter calibre adequado."),
    ("Impresso 3 - SISTEMA DE DRENAGEM TORÁCICA FECHADA", "Drenagem torácica em selo d'água realizada.")
]

for p in prints:
    cursor.execute('INSERT INTO station_prints (station_id, print_name, content) VALUES (?, ?, ?)', (station_id, p[0], p[1]))

conn.commit()
conn.close()

print("✅ Banco de dados criado e estação inserida com sucesso! (ID da estação:", station_id, ")")
