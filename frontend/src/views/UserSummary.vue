<script setup>
    import { ref, onMounted, computed } from 'vue'
    import { authStore } from '@/stores/auth'
    import LineChartComponent from '@/components/LineChartComponent.vue'
    import PieChartComponent from '@/components/PieChartComponent.vue'

    const authUserStore = authStore()
    const reservations = ref([])
    const isLoading = ref(true)

    const fetchData = async () => {
        try {
            const res = await fetch('http://localhost:5000/api/user_reservations', { 
                headers: { 'Authorization': `Bearer ${authUserStore.token}` }
            })
            if (res.ok) {
                reservations.value = await res.json()
            } else {
                reservations.value = []
            }
        } catch (e) {
            console.error("Error:", e)
        } finally {
            isLoading.value = false
        }
    }
    onMounted(() => fetchData())

const bookingAmountData = computed(() => {
    if (!reservations.value || reservations.value.length === 0) return null;

    const amounts = {}

    reservations.value.forEach(res => {
        if (!res.parking_timestamp) return; 

        const dateObj = new Date(res.parking_timestamp)
        const dateKey = dateObj.toISOString().split('T')[0] 

        const fee = parseFloat(res.total_fee) || 0

        amounts[dateKey] = (amounts[dateKey] || 0) + fee
    })

    const sortedLabels = Object.keys(amounts).sort()
    const sortedData = sortedLabels.map(date => amounts[date])

    return {
        labels: sortedLabels,
        datasets: [{
            label: 'Total Revenue ($)',
            borderColor: '#36A2EB',
            backgroundColor: '#9BD0F5',
            data: sortedData, 
            tension: 0.4
        }]
    }
})

const locationReservationData = computed(() => {
    if (!reservations.value || reservations.value.length === 0) return null;

    const counts = {}

    reservations.value.forEach(res => {
        const loc = res.location_name 
        
        counts[loc] = (counts[loc] || 0) + 1
    })

    const sortedLabels = Object.keys(counts)
    const sortedData = sortedLabels.map(loc => counts[loc])

    return {
        labels: sortedLabels,
        datasets: [{
            backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40'],
            data: sortedData
        }]
    }
})
    const chartOptions = { responsive: true, maintainAspectRatio: false }

</script>

<template>
    <div class="container my-5">
        <div id="divid" class="d-flex justify-content-center text-center"><h1>User Summary</h1></div>

        <div v-if="isLoading" class="text-center">Loading...</div>
        <div v-else-if="reservations.length === 0" class="text-center">
            <p>No reservations found.</p>
        </div>
        <div v-else class="row g-4">
            <div class="col-md-6">
                <div class="card p-3 shadow-sm h-100">
                    <h5 class="text-center">Booking Amount per Day</h5>
                    <LineChartComponent :chartData="bookingAmountData" :options="chartOptions" />
                </div>
            </div>
            <div class="col-md-6">
                <div class="card p-3 shadow-sm h-100">
                    <h5 class="text-center">Total Reservation per Location</h5>
                    <PieChartComponent :chartData="locationReservationData" :options="chartOptions" />
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
</style>
