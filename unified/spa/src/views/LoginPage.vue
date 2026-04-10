<script setup lang="ts">
import { reactive, ref } from 'vue'
import { RouterLink } from 'vue-router'

const darkMode = ref(false)

const form = reactive({
  email: '',
  password: '',
  remember: false,
})

const submitting = ref(false)

function onSubmit() {
  submitting.value = true
  window.setTimeout(() => {
    submitting.value = false
  }, 600)
}
</script>

<template>
  <div class="login-page min-vh-100 d-flex flex-column" :data-bs-theme="darkMode ? 'dark' : 'light'">
    <header class="position-sticky top-0 z-3">
      <nav class="navbar navbar-expand-lg bg-body-tertiary border-bottom">
        <div class="container py-2">
          <RouterLink class="navbar-brand fw-bold text-body-emphasis text-decoration-none" to="/">
            <span class="d-inline-flex align-items-center gap-2">
              <img src="/thursday.png" alt="Thursday AI" class="img-fluid" width="24" height="24" />
              Thursday AI
            </span>
          </RouterLink>

          <div class="d-flex align-items-center gap-2 ms-auto">
            <button
              class="btn btn-outline-secondary btn-sm"
              type="button"
              @click="darkMode = !darkMode"
            >
              {{ darkMode ? 'Light' : 'Dark' }}
            </button>
            <RouterLink class="btn btn-warning btn-sm fw-semibold text-dark" to="/">
              Back to home
            </RouterLink>
          </div>
        </div>
      </nav>
    </header>

    <main class="flex-grow-1 d-flex align-items-center justify-content-center py-5">
      <div class="container">
        <div class="row justify-content-center">
          <div class="col-12 col-sm-10 col-md-8 col-lg-5 col-xl-4">
            <div class="card border-0 shadow-sm rounded-4 overflow-hidden login-card">
              <div class="card-body p-4 p-md-5">
                <div class="text-center mb-4">
                  <div class="d-inline-flex align-items-center justify-content-center mb-3">
                  </div>
                  <h2 class="h3 fw-bold mb-2">Sign in</h2>
                  <span class="badge text-bg-warning fw-semibold rounded-pill px-3 py-2">
                      Welcome back
                    </span>
                </div>

                <form @submit.prevent="onSubmit">
                  <div class="mb-3">
                    <label class="form-label" for="login-email">Email</label>
                    <input
                      id="login-email"
                      v-model="form.email"
                      type="email"
                      class="form-control form-control-lg"
                      autocomplete="username"
                      placeholder="you@company.com"
                      required
                    />
                  </div>
                  <div class="mb-3">
                    <div class="d-flex justify-content-between align-items-center gap-2">
                      <label class="form-label mb-0" for="login-password">Password</label>
                      <a class="small link-secondary text-decoration-none" href="#" @click.prevent>
                        Forgot password?
                      </a>
                    </div>
                    <input
                      id="login-password"
                      v-model="form.password"
                      type="password"
                      class="form-control form-control-lg"
                      autocomplete="current-password"
                      placeholder="••••••••"
                      required
                    />
                  </div>
                  <div class="form-check mb-4">
                    <input
                      id="login-remember"
                      v-model="form.remember"
                      class="form-check-input"
                      type="checkbox"
                    />
                    <label class="form-check-label text-body-secondary" for="login-remember">
                      Keep me signed in on this device
                    </label>
                  </div>
                  <button
                    class="btn btn-warning btn-lg w-100 fw-semibold text-dark"
                    type="submit"
                    :disabled="submitting"
                  >
                    <span v-if="submitting" class="spinner-border spinner-border-sm me-2" aria-hidden="true" />
                    {{ submitting ? 'Signing in…' : 'Sign in' }}
                  </button>
                </form>

                <p class="text-body-secondary small text-center mt-4 mb-0">
                  New here?
                  <RouterLink class="link-body-emphasis fw-semibold text-decoration-none" to="/">
                    Learn more on the homepage
                  </RouterLink>
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>

    <footer class="border-top py-4 mt-auto">
      <div class="container text-center text-body-secondary small">
        © {{ new Date().getFullYear() }} Thursday AI. All rights reserved.
      </div>
    </footer>
  </div>
</template>

<style scoped>
.login-page {
  background: var(--bs-body-bg);
}

.login-card {
  background: var(--bs-body-bg);
  border: 1px solid color-mix(in srgb, var(--bs-border-color) 85%, transparent);
}
</style>
