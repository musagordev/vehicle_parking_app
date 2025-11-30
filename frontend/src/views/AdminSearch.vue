<script setup>
    import { ref, watch } from 'vue'
    import { authStore } from '@/stores/auth'

    const authUserStore = authStore()
    const searchQuery = ref('')
    const searchType = ref('parking_lot')
    const searchCategory = ref('')
    const results = ref([])
    const isLoading = ref(false)
    const hasSearched = ref(false)
    const errorMessage = ref('')
    const successMessage = ref('')

    watch(searchType, () => {
        searchCategory.value = ''
    })

    const performSearch = async () => {

        isLoading.value = true
        hasSearched.value = true
        results.value = []
        errorMessage.value = null
        successMessage.value = null

        try{
            const params = new URLSearchParams({
                q: searchQuery.value,
                type: searchType.value,
                category: searchCategory.value
        })

        const response = await fetch(`http://localhost:5000/api/admin_search?${params}`, {
            method: 'GET',
            headers: { 'Authorization': `Bearer ${authUserStore.token}` }
        })

        const data = await response.json()

        if(!response.ok){
            throw new Error(data.message || "There is an error!")
        }

        results.value=data.results
        successMessage.value="Successfully searched!"
    }catch(e){
        errorMessage.value = e.message
    }finally{
        isLoading.value=false
    }
}
</script>
<template>
    <div class="container my-5">
        <div id="divid" class="d-flex justify-content-center align-text-center">
            <h1> Search by Category </h1>
        </div>
        <div v-if="errorMessage">
            <p class="alert alert-danger col align-self-center"> <i class="bi bi-exclamation-triangle-fill"></i> {{ errorMessage }} </p>
        </div>
        <div v-else-if="successMessage">
            <p class="alert alert-success col align-self-center"><i class="bi bi-check-circle-fill"></i> {{ successMessage }} </p>
        </div>
        <div class="card p-4 bg-light shadow-sm mb-5">
            <form @submit.prevent="performSearch">
                <div class="row align-items-center">
                    <div class="col-md-3 d-flex justify-content-center">
                        <div class="form-check">
                            <input class="form-check-input" type="radio" value="parking_lot" v-model="searchType" id="typeLot">
                            <label class="form-check-label fw-bold" for="typeLot">Locations</label>
                        </div>
                        <div class="form-check ml-2">
                            <input class="form-check-input" type="radio" value="user" v-model="searchType" id="typeUser">
                            <label class="form-check-label fw-bold" for="typeUser">Users</label>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <select v-if="searchType==='parking_lot'" v-model="searchCategory" id="categoryLot" class="form-control" name="category">
                            <option value="">Choose a Category</option>
                            <option value="clot_id">Search by ID</option>
                            <option value="clot_city">Search by City</option>
                            <option value="clot_name">Search by Name</option>
                            <option value="clot_address">Search by Address</option>
                            <option value="clot_pincode">Search by Pin Code</option>
                            <option value="clot_price">Search by Price</option>
                        </select>
                        <select v-if="searchType==='user'" v-model="searchCategory" id="categoryUser" class="form-control" name="category">
                            <option value="">Choose a Category</option>
                            <option value="cu_id">Search by ID</option>
                            <option value="cu_city">Search by City</option>
                            <option value="cu_username">Search by Username</option>
                            <option value="cu_name">Search by Name</option>
                            <option value="cu_address">Search by Address</option>
                            <option value="cu_pincode">Search by Pin Code</option>
                            <option value="cu_email">Search by email</option>
                        </select>
                    </div>
                    <div class="col-md-4">
                        <input type="text" class="form-control form-control-lg" v-model="searchQuery" placeholder="Search..." required>
                    </div>
                    <div class="col-md-2">
                        <button type="submit" class="btn btn-secondary btn-secondary-custom btn-lg w-100">
                            <i class="bi bi-search"></i> Search
                        </button>
                    </div>
                </div>
            </form>
        </div>

        <div v-if="isLoading" class="text-center">
            <h3>Searching... <i class="bi bi-hourglass-split"></i></h3>
        </div>

        <div v-else-if="hasSearched && !errorMessage">
            <h4 class="mb-3 text-muted">
                Found <b>{{ results.length }}</b> result(s) for "<b>{{ searchQuery }}</b>" on chosen category!
            </h4>
            <div v-if="results.length === 0" class="alert alert-warning text-center">
                No records found. Try a different keyword.
            </div>

            <div v-if="searchType === 'parking_lot' && results.length > 0" class="row">
                <table class="table table-bordered table-hover table-striped">
                    <thead class="table-success">
                        <tr>
                            <th>ID</th>
                            <th>Location Name</th>
                            <th>Address</th>
                            <th>City</th>
                            <th>Pin Code</th>
                            <th>Price</th>
                            <th>Active</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-for="lot in results" :key="lot.parking_lot_id">
                            <td>#{{ lot.parking_lot_id }}</td>
                            <td><RouterLink id="link" :to="`/view-parking-lot/${lot.parking_lot_id}`">{{ lot.prime_location_name }}</RouterLink></td>
                            <td>{{ lot.address }}</td>
                            <td>{{ lot.lot_city }}</td>
                            <td>{{ lot.pin_code}}</td>
                            <td>${{ lot.price }}</td>
                            <td v-if="lot.is_active" class="text-success">Active</td>
                            <td v-else class="text-danger">Deleted</td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <div v-if="searchType === 'user' && results.length > 0" class="table-responsive">
                <table class="table table-bordered table-hover table-striped">
                    <thead class="table-success">
                        <tr>
                            <th>ID</th>
                            <th>Username</th>
                            <th>Full Name</th>
                            <th>Email</th>
                            <th>Address</th>
                            <th>City</th>
                            <th>Pin Code</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-for="user in results" :key="user.id">
                            <td>#{{ user.id }}</td>
                            <td>{{ user.username }}</td>
                            <td>{{ user.full_name }}</td>
                            <td>{{ user.email }}</td>
                            <td>{{ user.address }}</td>
                            <td>{{ user.user_city }}</td>
                            <td>{{ user.pin_code }}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</template>

<style scoped>
    #link{
        text-decoration: none;
        color: inherit;
    }
    #link:hover{
        text-decoration: underline;
    }
</style>