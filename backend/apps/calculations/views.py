from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .engine import BenefitIllustrationEngine
from .repositories import (
    create_illustration_request,
    save_illustration_results,
    mark_request_failed,
    get_user_illustrations,
    get_illustration_by_id
)
from .serializers import (
    CalculationInputSerializer,
    IllustrationRequestListSerializer,
    IllustrationRequestDetailSerializer,
)

class CalculateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CalculationInputSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'success': False, 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        engine = BenefitIllustrationEngine()
        
        try:
            # 1. Business Logic / Domain calculation
            entry_age = engine.calculate_age(data['dob'], data['policy_start_date'])
            annual_premium = engine.calculate_annual_premium(
                data['sum_assured'], entry_age, data['policy_term'], data['frequency']
            )

            # 2. Data Access Layer (Repository)
            req = create_illustration_request(request.user, data, entry_age, annual_premium)

            # 3. Generate Engine Results
            rows = engine.generate_illustration(data)
            
            # 4. Save via Repository
            save_illustration_results(req, rows)

            return Response({
                'success': True,
                'illustration': IllustrationRequestDetailSerializer(req).data,
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            if 'req' in locals():
                mark_request_failed(req, e)
            return Response({'success': False, 'errors': {'detail': str(e)}}, status=status.HTTP_400_BAD_REQUEST)


class IllustrationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = get_user_illustrations(request.user)
        serializer = IllustrationRequestListSerializer(qs, many=True)
        return Response({
            'success': True,
            'count': qs.count(),
            'illustrations': serializer.data,
        })


class IllustrationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        req = get_illustration_by_id(request.user, pk)
        if not req:
            return Response({'success': False, 'errors': {'detail': 'Not found.'}}, status=status.HTTP_404_NOT_FOUND)
            
        serializer = IllustrationRequestDetailSerializer(req)
        return Response({'success': True, 'illustration': serializer.data})
