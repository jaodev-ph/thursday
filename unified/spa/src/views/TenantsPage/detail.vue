<template>
  <section class="container-md py-4">
    <div class="row">
      <!-- Side Minimal Tabs -->
      <nav class="col-12 col-md-3 mb-3 mb-md-0">
        <ul class="nav flex-md-column flex-row nav-underline minimalist-tabs">
          <li class="nav-item mb-1" v-for="tab in tabs" :key="tab.key">
            <button
              class="nav-link minimalist-tab"
              :aria-current="activeTab === tab.key ? 'page' : undefined"
              :class="{ active: activeTab === tab.key }"
              @click="activeTab = tab.key"
              type="button"
            >
              <i :class="tab.icon" class="me-2" aria-hidden="true"></i>
              {{ tab.label }}
            </button>
          </li>
        </ul>
      </nav>

      <!-- Minimal Content Area -->
      <div class="col-12 col-md-9">
        <div
          v-if="activeTab === 'general'"
          class="tab-content minimalist-pane"
        >
        {{ fields }}
        <form>
          <div class="mb-3">
            <label for="tenantName" class="form-label">Name</label>
            <input
              type="text"
              id="tenantName"
              class="form-control"
              v-model="fields.name"
              placeholder="Enter tenant name"
            >
          </div>
          <div class="mb-3">
            <label for="tenantContactNumber" class="form-label">Contact Number</label>
            <input
              type="text"
              id="tenantContactNumber"
              class="form-control"
              v-model="fields.contact_number"
              placeholder="Enter contact number"
            >
          </div>
          <div class="mb-3">
            <label for="tenantEmail" class="form-label">Email Address</label>
            <input
              type="email"
              id="tenantEmail"
              class="form-control"
              v-model="fields.email_address"
              placeholder="Enter email address"
            >
          </div>
          <div class="mb-3">
            <label for="tenantAddress" class="form-label">Address</label>
            <input
              type="text"
              id="tenantAddress"
              class="form-control"
              v-model="fields.address"
              placeholder="Enter address"
            >
          </div>
          <div class="mb-3">
            <label for="tenantLogo" class="form-label">Logo URL</label>
            <input
              type="text"
              id="tenantLogo"
              class="form-control"
              v-model="fields.logo"
              placeholder="Enter logo URL"
            >
          </div>
          <div class="mb-3">
            <label for="tenantBotId" class="form-label">Bot ID</label>
            <input
              type="text"
              id="tenantBotId"
              class="form-control"
              v-model="fields.bot_id"
              placeholder="Enter bot ID"
            >
          </div>
          <div class="mb-3">
            <label for="tenantBusinessType" class="form-label">Business Type</label>
            <input
              type="text"
              id="tenantBusinessType"
              class="form-control"
              v-model="fields.business_type"
              placeholder="Enter business type"
            >
          </div>
        </form>
        </div>
        <div
          v-else-if="activeTab === 'integration'"
          class="tab-content minimalist-pane"
        >
          <h5 class="mb-3">Integration</h5>
          <div class="text-muted small">
            <!-- Integration details go here. -->
            <span>Integration details coming soon.</span>
          </div>
        </div>
        <div
          v-else-if="activeTab === 'security'"
          class="tab-content minimalist-pane"
        >
          <h5 class="mb-3">Security</h5>
          <div class="text-muted small">
            <!-- Security settings go here. -->
            <span>Security settings coming soon.</span>
          </div>
        </div>
      </div>
    <div class="d-flex justify-content-center mt-4">
      <div class=" me-2">
        <router-link
          :to="{ name: 'TenantsMain' }"
          class="btn btn-outline-secondary"
        >
          <i class="bi bi-arrow-left-circle me-1"></i>
          Back
        </router-link>
      </div>
      <button
        class="btn btn-primary"
        type="submit"
        form="tenant-detail-form"
      >
        <i class="bi bi-save"></i>
        Save
      </button>
    </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import useCrudDetail from '@/composables/useCrudDetail'
import { useRoute } from 'vue-router'

const route = useRoute()
console.log('route detail page', route.params._id)
const { fields, onLoad } = useCrudDetail({ moduleName: 'tenants' })

const tabs: Array<{
  key: 'general' | 'integration' | 'security'
  label: string
  icon: string
}> = [
  { key: 'general', label: 'General', icon: 'bi bi-building' },
  { key: 'integration', label: 'Integration', icon: 'bi bi-plug' },
  { key: 'security', label: 'Security', icon: 'bi bi-shield-lock' },
]

const activeTab = ref<'general' | 'integration' | 'security'>('general')

onMounted(() => {
  console.log('on mounted detail')
  onLoad()
  console.log('fields_jao_detail', fields.value)
})

</script>

<style scoped>
.minimalist-tabs {
  border: none;
  background: transparent;
  gap: 2px;
}
.minimalist-tab {
  background: none !important;
  border: none;
  border-left: 3px solid transparent;
  border-radius: 0;
  color: var(--bs-secondary-color);
  font-weight: 500;
  transition: color 0.15s, border-color 0.15s, background 0.15s;
  padding: 0.5rem 1rem;
  text-align: left;
}
.minimalist-tab.active, .minimalist-tab:focus {
  color: var(--bs-body-color);
  border-left-color: var(--bs-warning);
  background: var(--bs-warning-bg-subtle) !important;
}
.minimalist-pane {
  background: var(--bs-body-bg);
  border-radius: 0.375rem;
  padding: 2rem 1.5rem;
  border: 1px solid var(--bs-border-color);
  min-height: 180px;
  box-shadow: 0 1px 2px rgba(37,39,39,0.03);
}
@media (max-width: 767.98px) {
  .minimalist-tabs {
    flex-direction: row !important;
    justify-content: center;
    margin-bottom: 1rem;
  }
  .minimalist-tab {
    border-left: none;
    border-bottom: 3px solid transparent;
    border-radius: 0;
    text-align: center;
    padding: 0.5rem 1rem;
  }
  .minimalist-tab.active, .minimalist-tab:focus {
    border-bottom-color: var(--bs-warning);
    border-left-color: transparent;
  }
}
</style>