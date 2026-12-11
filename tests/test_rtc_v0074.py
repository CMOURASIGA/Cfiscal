"""Contrato isolado da migração V0074 oficial. Não toca bancos reais.
Executar: python3 -m unittest tests/test_rtc_v0074.py -v
"""
import sqlite3
import unittest

V0074 = """
INSERT INTO VERSAO_BASE_DADO (VRBD_DATA, VRBD_VERSAO_BASE_DADO, VRBD_DESCRICAO) VALUES
(datetime('2026-11-26'),'V0074','Ajusta as vigências das tabelas CLASSIF_NBS_INDOP_LC e INDICADOR_OPERACAO_IBS_CBS.');
UPDATE CLASSIF_NBS_INDOP_LC SET CNIL_FIM_VIGENCIA = '2026-12-06' WHERE CNIL_FIM_VIGENCIA = '2026-11-30';
UPDATE CLASSIF_NBS_INDOP_LC SET CNIL_INICIO_VIGENCIA = '2026-12-07' WHERE CNIL_INICIO_VIGENCIA = '2026-12-01';
UPDATE INDICADOR_OPERACAO_IBS_CBS SET IOIC_FIM_VIGENCIA = '2026-12-06' WHERE IOIC_FIM_VIGENCIA = '2026-11-30';
UPDATE INDICADOR_OPERACAO_IBS_CBS SET IOIC_INICIO_VIGENCIA = '2026-12-07' WHERE IOIC_INICIO_VIGENCIA = '2026-12-01';
"""

class TestV0074(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.db.executescript("""
        CREATE TABLE VERSAO_BASE_DADO (VRBD_DATA TEXT,VRBD_VERSAO_BASE_DADO TEXT,VRBD_DESCRICAO TEXT);
        CREATE TABLE CLASSIF_NBS_INDOP_LC (id INTEGER, CNIL_INICIO_VIGENCIA TEXT,CNIL_FIM_VIGENCIA TEXT);
        CREATE TABLE INDICADOR_OPERACAO_IBS_CBS (id INTEGER, IOIC_INICIO_VIGENCIA TEXT,IOIC_FIM_VIGENCIA TEXT);
        INSERT INTO CLASSIF_NBS_INDOP_LC VALUES (1,'2026-11-01','2026-11-30'),(2,'2026-12-01','2027-12-31'),(3,'2026-01-01','2026-05-31');
        INSERT INTO INDICADOR_OPERACAO_IBS_CBS VALUES (1,'2026-11-01','2026-11-30'),(2,'2026-12-01','2027-12-31'),(3,'2026-01-01','2026-05-31');
        """)
    def tearDown(self):
        self.db.close()
    def active(self,table,start,end,day):
        return [r[0] for r in self.db.execute(f'SELECT id FROM {table} WHERE {start}<=? AND {end}>=? ORDER BY id',(day,day))]
    def test_boundaries_both_tables(self):
        for table,start,end in [
            ('CLASSIF_NBS_INDOP_LC','CNIL_INICIO_VIGENCIA','CNIL_FIM_VIGENCIA'),
            ('INDICADOR_OPERACAO_IBS_CBS','IOIC_INICIO_VIGENCIA','IOIC_FIM_VIGENCIA'),
        ]:
            with self.subTest(table=table):
                self.assertEqual(self.active(table,start,end,'2026-12-01'),[2])
                self.assertEqual(self.active(table,start,end,'2026-12-06'),[2])
        self.db.executescript(V0074)
        for table,start,end in [
            ('CLASSIF_NBS_INDOP_LC','CNIL_INICIO_VIGENCIA','CNIL_FIM_VIGENCIA'),
            ('INDICADOR_OPERACAO_IBS_CBS','IOIC_INICIO_VIGENCIA','IOIC_FIM_VIGENCIA'),
        ]:
            for day,expected in [('2026-11-30',[1]),('2026-12-01',[1]),('2026-12-06',[1]),('2026-12-07',[2]),('2027-01-01',[2])]:
                with self.subTest(table=table,day=day):self.assertEqual(self.active(table,start,end,day),expected)
    def test_unchanged_row(self):
        self.db.executescript(V0074)
        for table,start,end in [
            ('CLASSIF_NBS_INDOP_LC','CNIL_INICIO_VIGENCIA','CNIL_FIM_VIGENCIA'),
            ('INDICADOR_OPERACAO_IBS_CBS','IOIC_INICIO_VIGENCIA','IOIC_FIM_VIGENCIA'),
        ]:
            self.assertEqual(self.db.execute(f'SELECT {start},{end} FROM {table} WHERE id=3').fetchone(),('2026-01-01','2026-05-31'))
    def test_version(self):
        self.db.executescript(V0074)
        self.assertEqual(self.db.execute('SELECT VRBD_VERSAO_BASE_DADO FROM VERSAO_BASE_DADO').fetchone(),('V0074',))
    def test_two_changed_rows_each_table(self):
        for table,start,end in [
            ('CLASSIF_NBS_INDOP_LC','CNIL_INICIO_VIGENCIA','CNIL_FIM_VIGENCIA'),
            ('INDICADOR_OPERACAO_IBS_CBS','IOIC_INICIO_VIGENCIA','IOIC_FIM_VIGENCIA'),
        ]:
            before=self.db.execute(f'SELECT id,{start},{end} FROM {table} ORDER BY id').fetchall()
            if table=='CLASSIF_NBS_INDOP_LC':self.db.executescript(V0074)
            after=self.db.execute(f'SELECT id,{start},{end} FROM {table} ORDER BY id').fetchall()
            self.assertEqual(sum(x!=y for x,y in zip(before,after)),2)
