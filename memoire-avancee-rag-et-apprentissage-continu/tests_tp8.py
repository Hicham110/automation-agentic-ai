import unittest
from unittest.mock import patch
from agent import (Course_Search, Calculator, Schedule_Checker, Report_Generator,
                   questions, agent, catalogue, schedule)

class TestsTP8(unittest.TestCase):
    def test_recherche(self):
        for nom,n in [("AI Agentic",6),("machine learning",8),("Deep Learning",5)]:
            self.assertEqual(Course_Search(nom)["sessions"],n)
        with self.assertRaises(ValueError):
            Course_Search("Robotique")

    def test_arithmetique(self):
        for op,a,b,r in [("+",2,3,5),("*",6,3,18),("/",9,2,4.5)]:
            self.assertEqual(Calculator(op,a,b),r)
        for op in ["/","-"]:
            with self.assertRaises(ValueError):
                Calculator(op,2,0)

    def test_creneaux(self):
        self.assertEqual(Schedule_Checker("lundi")["conflicts"],
            [{"courses":["AI Agentic","Machine Learning"],"start":10,"end":12}])
        self.assertFalse(Schedule_Checker("Tuesday")["conflicts"])
        self.assertEqual(Schedule_Checker("mercredi")["count"],0)
        with patch("agent.schedule",[schedule[0],dict(schedule[1],start=12,end=14)]):
            self.assertFalse(Schedule_Checker("Monday")["conflicts"])

    def test_rapports(self):
        for j,texte in [("lundi","10 h à 12 h"),("mardi","aucun conflit")]:
            r=Report_Generator({"AI Agentic":18},18,[Schedule_Checker(j)])
            self.assertIn(texte,r)
            self.assertIn("18 h",r)

    def test_catalogue(self):
        self.assertEqual(len(catalogue),4)
        for v in catalogue.values():
            self.assertTrue(v["parameters"] and v["description"] and v["returns"])

    def test_quatre_demandes(self):
        recherche=["Course_Search","Calculator"]
        total=recherche*2+["Calculator"]+recherche+["Calculator"]
        jour=["Schedule_Checker"]
        for q,attendu,outils in zip(questions,["18 h","49 h","10 h à 12 h","49 h"],
                         [recherche,total,jour,total+jour*2+["Report_Generator"]]):
            r=agent(q)
            self.assertTrue(r["ok"],r)
            self.assertIn(attendu,r["reponse"])
            self.assertEqual([e["outil"] for e in r["trace"]],outils)
        self.assertIn("10 h à 12 h",r["reponse"])
        self.assertIn("Mardi : aucun conflit",r["reponse"])

    def test_limites(self):
        for q in ["Cours Robotique","12 / 0","6 - 2",""]:
            self.assertFalse(agent(q)["ok"])
        r=agent(questions[-1],limite=2)
        self.assertFalse(r["ok"])
        self.assertEqual(len(r["trace"]),2)

    def test_outil_defaillant(self):
        with patch.dict(catalogue["Calculator"],fonction=lambda *args:None):
            r=agent(questions[0])
            self.assertFalse(r["ok"])
            self.assertIn("inattendu",r["reponse"])

if __name__=="__main__":
    unittest.main(verbosity=2)
