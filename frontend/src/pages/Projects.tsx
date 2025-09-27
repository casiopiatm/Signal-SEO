import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FolderKanban, Plus, Play, Clock, CheckCircle, Trash2 } from 'lucide-react';
import { projectsAPI } from '../services/api';
import { Project } from '../types';

const Projects: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      const data = await projectsAPI.getAll();
      setProjects(data);
    } catch (error) {
      console.error('Failed to load projects:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleStartCrawl = async (projectId: number) => {
    try {
      await projectsAPI.startCrawl(projectId);
      alert('Crawl started successfully!');
      loadProjects();
    } catch (error) {
      console.error('Failed to start crawl:', error);
      alert('Failed to start crawl');
    }
  };

  const handleDelete = async (projectId: number) => {
    if (window.confirm('Are you sure you want to delete this project?')) {
      try {
        await projectsAPI.delete(projectId);
        loadProjects();
      } catch (error) {
        console.error('Failed to delete project:', error);
        alert('Failed to delete project');
      }
    }
  };

  return (
    <div>
      <div className="confluence-header" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div>
          <h1 className="confluence-title">Projects</h1>
          <p className="confluence-subtitle">Manage your SEO analysis projects</p>
        </div>
        <button
          onClick={() => setShowCreateModal(true)}
          className="confluence-btn confluence-btn-primary"
        >
          <Plus size={18} />
          New Project
        </button>
      </div>

      {loading ? (
        <div className="confluence-card">
          <p>Loading projects...</p>
        </div>
      ) : projects.length === 0 ? (
        <div className="confluence-card" style={{ textAlign: 'center', padding: '64px 32px' }}>
          <FolderKanban size={64} color="#C1C7D0" style={{ margin: '0 auto 24px' }} />
          <h2 style={{ fontSize: '20px', fontWeight: '600', marginBottom: '8px', color: '#172B4D' }}>
            No projects yet
          </h2>
          <p style={{ color: '#8993A4', marginBottom: '24px' }}>
            Create your first project to start analyzing your website's SEO
          </p>
          <button
            onClick={() => setShowCreateModal(true)}
            className="confluence-btn confluence-btn-primary"
          >
            <Plus size={18} />
            Create Your First Project
          </button>
        </div>
      ) : (
        <div className="confluence-grid confluence-grid-3">
          {projects.map((project) => (
            <div key={project.id} className="confluence-card">
              <div style={{ marginBottom: '16px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                  <h3 style={{ fontSize: '18px', fontWeight: '600', color: '#172B4D' }}>
                    {project.name}
                  </h3>
                  {project.is_active ? (
                    <span className="confluence-badge confluence-badge-completed">
                      <CheckCircle size={12} style={{ display: 'inline', marginRight: '4px' }} />
                      Active
                    </span>
                  ) : (
                    <span className="confluence-badge" style={{ backgroundColor: '#F4F5F7', color: '#8993A4' }}>
                      Inactive
                    </span>
                  )}
                </div>
                <p style={{ fontSize: '14px', color: '#5E6C84', marginBottom: '4px' }}>
                  {project.domain}
                </p>
                <p style={{ fontSize: '12px', color: '#8993A4' }}>
                  {project.start_url}
                </p>
              </div>

              <div style={{
                display: 'flex',
                gap: '16px',
                padding: '12px',
                backgroundColor: '#FAFBFC',
                borderRadius: '6px',
                marginBottom: '16px',
              }}>
                <div>
                  <div style={{ fontSize: '12px', color: '#8993A4' }}>Max Pages</div>
                  <div style={{ fontSize: '16px', fontWeight: '600', color: '#172B4D' }}>
                    {project.max_pages}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '12px', color: '#8993A4' }}>Max Depth</div>
                  <div style={{ fontSize: '16px', fontWeight: '600', color: '#172B4D' }}>
                    {project.max_depth}
                  </div>
                </div>
              </div>

              {project.last_crawled_at && (
                <div style={{ fontSize: '12px', color: '#8993A4', marginBottom: '16px' }}>
                  <Clock size={12} style={{ display: 'inline', marginRight: '4px' }} />
                  Last crawled: {new Date(project.last_crawled_at).toLocaleString()}
                </div>
              )}

              <div style={{ display: 'flex', gap: '8px' }}>
                <Link
                  to={`/projects/${project.id}`}
                  className="confluence-btn confluence-btn-secondary"
                  style={{ flex: 1, justifyContent: 'center' }}
                >
                  View Details
                </Link>
                <button
                  onClick={() => handleStartCrawl(project.id)}
                  className="confluence-btn confluence-btn-primary"
                  style={{ flex: 1, justifyContent: 'center' }}
                >
                  <Play size={16} />
                  Crawl
                </button>
                <button
                  onClick={() => handleDelete(project.id)}
                  className="confluence-btn confluence-btn-secondary"
                  style={{ padding: '8px' }}
                >
                  <Trash2 size={16} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {showCreateModal && <CreateProjectModal onClose={() => setShowCreateModal(false)} onSuccess={loadProjects} />}
    </div>
  );
};

const CreateProjectModal: React.FC<{ onClose: () => void; onSuccess: () => void }> = ({ onClose, onSuccess }) => {
  const [formData, setFormData] = useState({
    name: '',
    domain: '',
    start_url: '',
    max_pages: 50,
    max_depth: 3,
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      await projectsAPI.create(formData);
      onSuccess();
      onClose();
    } catch (error) {
      console.error('Failed to create project:', error);
      alert('Failed to create project');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      backgroundColor: 'rgba(9, 30, 66, 0.54)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000,
    }}>
      <div className="confluence-card" style={{ width: '100%', maxWidth: '500px', margin: '0 16px' }}>
        <div className="confluence-card-header">
          <h2 className="confluence-card-title">Create New Project</h2>
        </div>
        <form onSubmit={handleSubmit}>
          <div style={{ marginBottom: '16px' }}>
            <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '8px' }}>
              Project Name
            </label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              required
              style={{
                width: '100%',
                padding: '10px 12px',
                border: '1px solid #DFE1E6',
                borderRadius: '6px',
                fontSize: '14px',
              }}
            />
          </div>

          <div style={{ marginBottom: '16px' }}>
            <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '8px' }}>
              Domain
            </label>
            <input
              type="text"
              value={formData.domain}
              onChange={(e) => setFormData({ ...formData, domain: e.target.value })}
              required
              placeholder="example.com"
              style={{
                width: '100%',
                padding: '10px 12px',
                border: '1px solid #DFE1E6',
                borderRadius: '6px',
                fontSize: '14px',
              }}
            />
          </div>

          <div style={{ marginBottom: '16px' }}>
            <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '8px' }}>
              Start URL
            </label>
            <input
              type="url"
              value={formData.start_url}
              onChange={(e) => setFormData({ ...formData, start_url: e.target.value })}
              required
              placeholder="https://example.com"
              style={{
                width: '100%',
                padding: '10px 12px',
                border: '1px solid #DFE1E6',
                borderRadius: '6px',
                fontSize: '14px',
              }}
            />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '24px' }}>
            <div>
              <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '8px' }}>
                Max Pages
              </label>
              <input
                type="number"
                value={formData.max_pages}
                onChange={(e) => setFormData({ ...formData, max_pages: parseInt(e.target.value) })}
                required
                min="1"
                style={{
                  width: '100%',
                  padding: '10px 12px',
                  border: '1px solid #DFE1E6',
                  borderRadius: '6px',
                  fontSize: '14px',
                }}
              />
            </div>
            <div>
              <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '8px' }}>
                Max Depth
              </label>
              <input
                type="number"
                value={formData.max_depth}
                onChange={(e) => setFormData({ ...formData, max_depth: parseInt(e.target.value) })}
                required
                min="1"
                style={{
                  width: '100%',
                  padding: '10px 12px',
                  border: '1px solid #DFE1E6',
                  borderRadius: '6px',
                  fontSize: '14px',
                }}
              />
            </div>
          </div>

          <div style={{ display: 'flex', gap: '8px' }}>
            <button
              type="button"
              onClick={onClose}
              className="confluence-btn confluence-btn-secondary"
              style={{ flex: 1 }}
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="confluence-btn confluence-btn-primary"
              style={{ flex: 1 }}
            >
              {loading ? 'Creating...' : 'Create Project'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default Projects;