import React, { useState } from "react";
import { ShieldCheck, Lock, UserPlus, LogIn } from "lucide-react";
import { authApi } from "../services/api";
import type { AuthUser, UserRole } from "../types/banking";
import { WelcomeVisual } from "./WelcomeVisual";

interface AuthViewProps {
  onSuccess: (user: AuthUser) => void;
}

export const AuthView: React.FC<AuthViewProps> = ({ onSuccess }) => {
  const [isSignup, setIsSignup] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [role, setRole] = useState<UserRole>("learner");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setInfo(null);
    setLoading(true);
    try {
      if (isSignup) {
        await authApi.signup(username, password, role, displayName || username);
        setInfo("Account created! Please sign in.");
        setIsSignup(false);
      } else {
        const res = await authApi.login(username, password);
        onSuccess(res.user);
      }
    } catch (err: any) {
      setError(err.message || "Authentication failed");
    } finally {
      setLoading(false);
    }
  };

  const quickDemoLogin = async (u: string, p: string) => {
    setError(null);
    setLoading(true);
    try {
      const res = await authApi.login(u, p);
      onSuccess(res.user);
    } catch (err: any) {
      setError(err.message || "Demo login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-screen">
      <div className="auth-layout">
      <section className="auth-intro">
        <div className="welcome-eyebrow"><ShieldCheck size={17} /> Money-Smart</div>
        <h1>Your Money. Your Knowledge. Your Confidence.</h1>
        <p>Understand banking and stay safer with your personal AI banking tutor.</p>
        <div className="auth-art"><WelcomeVisual /></div>
      </section>
      <div className="auth-card">
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 16 }}>
          <div className="brand-icon">
            <ShieldCheck size={22} />
          </div>
          <div>
            <h2 style={{ margin: 0, fontSize: "1.2rem" }}>Money-Smart Banking Tutor</h2>
            <p style={{ margin: 0, fontSize: "0.82rem", color: "#475569" }}>
              Indian Banking &amp; UPI Safety Literacy
            </p>
          </div>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="auth-username">Username</label>
            <input
              id="auth-username"
              type="text"
              required
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="e.g. learner_demo"
            />
          </div>

          {isSignup && (
            <>
              <div className="form-group">
                <label htmlFor="auth-display">Display Name</label>
                <input
                  id="auth-display"
                  type="text"
                  value={displayName}
                  onChange={(e) => setDisplayName(e.target.value)}
                  placeholder="e.g. Asha Devi"
                />
              </div>
              <div className="form-group">
                <label htmlFor="auth-role">Role</label>
                <select
                  id="auth-role"
                  value={role}
                  onChange={(e) => setRole(e.target.value as UserRole)}
                >
                  <option value="learner">Learner</option>
                  <option value="trainer">Camp Trainer</option>
                  <option value="admin">Admin</option>
                </select>
              </div>
            </>
          )}

          <div className="form-group">
            <label htmlFor="auth-password">Password</label>
            <input
              id="auth-password"
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
            />
          </div>

          {error && <div className="alert-error">{error}</div>}
          {info && (
            <div style={{ marginTop: 10, color: "#16a34a", fontSize: "0.86rem", fontWeight: 600 }}>
              {info}
            </div>
          )}

          <button
            type="submit"
            className="btn btn-primary"
            style={{ width: "100%", marginTop: 14 }}
            disabled={loading}
          >
            {isSignup ? <UserPlus size={16} /> : <LogIn size={16} />}
            {loading ? "Please wait..." : isSignup ? "Create Demo Account" : "Sign In"}
          </button>
        </form>

        <div style={{ textAlign: "center", marginTop: 12 }}>
          <button
            type="button"
            className="btn btn-secondary"
            style={{ width: "100%" }}
            onClick={() => {
              setIsSignup(!isSignup);
              setError(null);
            }}
          >
            {isSignup ? "Already have an account? Sign In" : "New user? Register Demo Account"}
          </button>
        </div>

        <div style={{ marginTop: 18, paddingTop: 14, borderTop: "1px solid #e2e8f0" }}>
          <div style={{ fontSize: "0.78rem", color: "#475569", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
            <Lock size={14} /> One-Click Synthetic Demo Logins:
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            <button
              type="button"
              className="btn btn-secondary"
              style={{ flex: 1, fontSize: "0.78rem", padding: "6px 8px" }}
              onClick={() => quickDemoLogin("learner_demo", "Learner@123")}
              disabled={loading}
            >
              Learner
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              style={{ flex: 1, fontSize: "0.78rem", padding: "6px 8px" }}
              onClick={() => quickDemoLogin("trainer_demo", "Trainer@123")}
              disabled={loading}
            >
              Trainer
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              style={{ flex: 1, fontSize: "0.78rem", padding: "6px 8px" }}
              onClick={() => quickDemoLogin("admin_demo", "Admin@123")}
              disabled={loading}
            >
              Admin
            </button>
          </div>
        </div>
      </div>
      </div>
    </div>
  );
};
