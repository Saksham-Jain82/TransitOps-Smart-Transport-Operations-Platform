// TransitOps – Supabase shared client
// Loaded on every page via <script> tag

const SUPABASE_URL = "https://rnxnofxxzrwhvsglwxpq.supabase.co";
const SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJueG5vZnh4enJ3aHZzZ2x3eHBxIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODM4MzU0ODgsImV4cCI6MjA5OTQxMTQ4OH0.8QUPhP6olIJzK8qzJCaSmiCzypwP10GO56LIFH9uFU4";

// Initialise client (supabase-js loaded via CDN before this file)
const _supabase = supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY);

/**
 * Returns the current session or null.
 */
async function getSession() {
    const { data: { session } } = await _supabase.auth.getSession();
    return session;
}

/**
 * Guard for action buttons.
 * If user is not signed in → redirect to auth.html?redirect=<currentPage>
 * Returns true if signed in, false otherwise.
 */
async function requireAuth() {
    const session = await getSession();
    if (!session) {
        const currentPage = window.location.pathname.split('/').pop() || 'index.html';
        window.location.href = `auth.html?redirect=${encodeURIComponent(currentPage)}`;
        return false;
    }
    return true;
}

/**
 * Sign out and reload page.
 */
async function signOut() {
    await _supabase.auth.signOut();
    window.location.reload();
}

/**
 * Call on DOMContentLoaded to update the top-bar avatar with
 * the signed-in user's initials (if any).
 */
async function initTopBar() {
    const session = await getSession();
    // Find avatar div – look for the onclick-registered avatar
    const avatarDivs = document.querySelectorAll('[onclick*="registration.html"], [onclick*="auth.html"]');
    avatarDivs.forEach(el => {
        el.onclick = null; // clear old link
        if (session) {
            const email = session.user.email || '';
            const initials = email.substring(0, 2).toUpperCase();
            el.innerHTML = `<span class="w-full h-full flex items-center justify-center text-xs font-bold text-on-secondary bg-secondary rounded-full">${initials}</span>`;
            el.title = email;
            el.style.cursor = 'pointer';
            el.onclick = () => {
                if (confirm(`Signed in as ${email}\n\nClick OK to Sign Out.`)) signOut();
            };
        } else {
            el.innerHTML = `<span class="material-symbols-outlined text-on-surface-variant" style="font-size:20px">person</span>`;
            el.title = 'Sign In / Sign Up';
            el.style.cursor = 'pointer';
            el.onclick = () => { window.location.href = 'auth.html'; };
        }
    });
}

document.addEventListener('DOMContentLoaded', initTopBar);
