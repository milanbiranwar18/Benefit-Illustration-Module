from datetime import date
from rest_framework import serializers
from .models import IllustrationRequest, IllustrationResult

class IllustrationResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = IllustrationResult
        exclude = ('id', 'request')

class IllustrationRequestDetailSerializer(serializers.ModelSerializer):
    results = IllustrationResultSerializer(many=True, read_only=True)

    class Meta:
        model = IllustrationRequest
        fields = '__all__'

class IllustrationRequestListSerializer(serializers.ModelSerializer):
    class Meta:
        model = IllustrationRequest
        fields = (
            'id', 'policy_type', 'sum_assured', 'policy_term',
            'premium_paying_term', 'frequency', 'entry_age',
            'annual_premium', 'status', 'created_at',
        )

class CalculationInputSerializer(serializers.Serializer):
    dob = serializers.DateField()
    policy_start_date = serializers.DateField(required=False, default=date.today)
    sum_assured = serializers.FloatField(min_value=100000)
    policy_term = serializers.IntegerField(min_value=10, max_value=30)
    premium_paying_term = serializers.IntegerField(min_value=5)
    frequency = serializers.ChoiceField(choices=['annual', 'semi_annual', 'quarterly', 'monthly'])
    policy_type = serializers.ChoiceField(choices=['endowment', 'money_back', 'term'])
    riders = serializers.ListField(child=serializers.CharField(), required=False, default=list)

    def validate_sum_assured(self, value):
        if value % 1000 != 0:
            raise serializers.ValidationError("Sum Assured must be a multiple of 1,000.")
        return value

    def validate(self, attrs):
        # 1. Premium paying term <= policy term
        ppt = attrs.get('premium_paying_term')
        pt = attrs.get('policy_term')
        if ppt and pt and ppt > pt:
            raise serializers.ValidationError({'premium_paying_term': "Cannot exceed Policy Term."})

        # 2. Age calculations and checks
        dob = attrs.get('dob')
        start_date = attrs.get('policy_start_date')
        if dob and start_date:
            age = start_date.year - dob.year
            if (start_date.month, start_date.day) < (dob.month, dob.day):
                age -= 1
            
            # Entry age 18 to 65
            if age < 18 or age > 65:
                raise serializers.ValidationError({'dob': "Entry age must be between 18 and 65."})
            
            # Maturity age <= 75
            if age + pt > 75:
                raise serializers.ValidationError({'policy_term': "Maturity age cannot exceed 75 years."})

        return attrs
