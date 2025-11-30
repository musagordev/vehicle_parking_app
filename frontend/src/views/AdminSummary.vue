<script setup>
    import { ref, onMounted, computed } from 'vue'
    import { authStore } from '@/stores/auth'
    import BarChartComponent from '@/components/BarChartComponent.vue'
    import LineChartComponent from '@/components/LineChartComponent.vue'
    import DoughnutChartComponent from '@/components/DoughnutComponent.vue'
    import PieChartComponent from '@/components/PieChartComponent.vue'

    const authUserStore = authStore()
    const parkingLots = ref([])
    const reservations = ref([])
    const isLoading = ref(true)

    const fetchData = async () => {
        try {
            const [lotsRes, resRes] = await Promise.all([
                fetch('http://localhost:5000/api/parkinglots', { headers: { 'Authorization': `Bearer ${authUserStore.token}` }}),
                fetch('http://localhost:5000/api/all_reservations', { headers: { 'Authorization': `Bearer ${authUserStore.token}` }})
            ])

            parkingLots.value = await lotsRes.json()
            reservations.value = await resRes.json()
        } catch (e) {
            console.error("Error:", e)
        } finally {
            isLoading.value = false
        }
    }
    onMounted(() => fetchData())

    const occupancyData = computed(() => {
        if (!parkingLots.value || parkingLots.value.length === 0) {
            return { labels: [], datasets: [] }
        }
        const labels = parkingLots.value.filter(lot => lot.is_active).map(lot => lot.prime_location_name)
        const occupiedData = parkingLots.value.filter(lot => lot.is_active).map(lot => lot.parkingspots.filter(s => s.status_code=='O' && s.is_active).length)
        const availableData = parkingLots.value.filter(lot => lot.is_active).map(lot => lot.parkingspots.filter(s => s.status_code=='A' && s.is_active).length)

        return {
            labels,
            datasets: [
            { label: 'Occupied', backgroundColor: 'red', data: occupiedData },
            { label: 'Available', backgroundColor: 'green', data: availableData }
            ]
        }
    })

    const timelineData = computed(() => {
        const counts = {}
        reservations.value.forEach(res => {
            const date = res.parking_timestamp.split('T')[0]
            counts[date] = (counts[date] || 0) + 1
    })

    return {
        labels: Object.keys(counts).sort(),
        datasets: [{
            label: 'Daily Reservation',
            borderColor: '#36A2EB',
            backgroundColor: '#9BD0F5',
            data: Object.values(counts),
            tension: 0.4
        }]
        }
    })

    const incomeData = computed(() => {
        const income = {}
        reservations.value.forEach(res => {
            const locName = res.location_name || "Unknown"
            income[locName] = (income[locName] || 0) + (res.total_fee || 0)
        })

        return {
            labels: Object.keys(income),
            datasets: [{
            backgroundColor: ['#4BC0C0', '#FF9F40', '#9966FF', '#FF6384', '#C9CBCF'],
            data: Object.values(income)
            }]
        }
    })

    const userStatsData = computed(() => {
        const userCounts = {}
        reservations.value.forEach(res => {
            const user = res.username || `User #${res.user_id}`
            userCounts[user] = (userCounts[user] || 0) + 1
        })
        return {
            labels: Object.keys(userCounts),
            datasets: [{
            backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF'],
            data: Object.values(userCounts)
            }]
        }
    })

    const frequencyData = computed(() => {
        const counts = {}
        reservations.value.forEach(res => {
            const loc = res.location_name || "Unknown"
            counts[loc] = (counts[loc] || 0) + 1
        })
        return {
            labels: Object.keys(counts),
            datasets: [{
                backgroundColor: ['#FF9F40', '#FF6384', '#4BC0C0', '#9966FF', '#36A2EB'],
                data: Object.values(counts)
            }]
        }
    })

    const chartOptions = { responsive: true, maintainAspectRatio: false }

</script>

<template>
    <div class="container my-5">
        <div id="divid" class="d-flex justify-content-center text-center"><h1>Admin Summary</h1></div>

        <div v-if="isLoading" class="text-center">Loading...</div>
        <div v-else class="row g-4">
            <div class="col-md-6">
                <div class="card p-3 shadow-sm h-100">
                    <h5 class="text-center">Availability of Parking Lots</h5>
                    <BarChartComponent :chartData="occupancyData" :options="chartOptions" />
                </div>
            </div>
            <div class="col-md-6">
                <div class="card p-3 shadow-sm h-100">
                    <h5 class="text-center">Daily Reservations</h5>
                    <LineChartComponent :chartData="timelineData" :options="chartOptions" />
                </div>
            </div>
            <div class="col-md-6">
                <div class="card p-3 shadow-sm h-100">
                    <h5 class="text-center">Income by Location</h5>
                    <DoughnutChartComponent :chartData="incomeData" :options="chartOptions" />
                </div>
            </div>
            <div class="col-md-6">
                <div class="card p-3 shadow-sm h-100">
                    <h5 class="text-center">User Statistics</h5>
                    <DoughnutChartComponent :chartData="userStatsData" :options="chartOptions" />
                </div>
            </div>
            <div class="col-md-6">
                <div class="card p-3 shadow-sm h-100">
                    <h5 class="text-center">Reservation Frequency by Lot</h5>
                    <PieChartComponent :chartData="frequencyData" :options="chartOptions" />
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
</style>