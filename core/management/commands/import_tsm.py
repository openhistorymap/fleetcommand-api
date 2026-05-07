from django.core.management.base import BaseCommand, CommandError
import csv
from core.models import * 

class Command(BaseCommand):
    help = "Closes the specified poll for voting"

    def handle(self, *args, **options):
        operators = {
            "UES": ShipOperator.objects.filter(name__icontains="United").first(),
            "UFS": ShipOperator.objects.filter(name__icontains="Starfleet").first()
        }

        print(operators)
        return 1
        with open('tsm.tsv') as fin:
            data = csv.DictReader(fin,  delimiter="\t")
            for row in data:
                print(row)
                opr = None
                if "UES" in row['Name']:
                    opr = operators['UES']
                else:
                    opr = operators['UFS']
                if ShipModel.objects.filter(operator = opr, name__icontains=row['Class']).count() ==0:
                    print('adding Model')
                    sm = ShipModel()
                    sm.oprator = opr
                    sm.name = row['Class'] + " Class"
                    sm.save()
                else:
                    sm = ShipModel.objects.filter(operator = opr, name__icontains=row['Class']).first()
                if Ship.objects.filter(name=row['Name']).count() == 0 :
                    print('adding ship')
                    s = Ship()
                    s.canon = "tsm"
                    s.callsign = row['Number']
                    s.name = row['Name']
                    s.model = sm
                    s.save()

                    